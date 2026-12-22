#!/usr/bin/env python3
"""편집을 시작하기 전의 DaVinci Resolve 프로젝트를 만든다. DaVinci Resolve 외부 스크립팅 API만 쓴다.

  python3 prepare_project.py --folder DIR [--name NAME] [--fps N] [--spare-video 3] [--dry-run] [--selftest]

새 프로젝트 생성 -> 1920x1080 -> 폴더 import -> 프레임레이트 -> 라우드니스 기준 -> 빈 타임라인(<이름>-v1) -> 트랙 생성과 이름 -> 저장 순서다.
같은 이름의 프로젝트가 있으면 만들지 않고 멈춘다. 기존 프로젝트는 건드리지 않는다.
"""
import argparse
import os
import sys

WIDTH, HEIGHT = "1920", "1080"
FALLBACK_FPS = 30.0
LOUDNESS_LUFS = "-14"          # 라우드니스 미터 기준. Resolve 기본값은 -23
START_TIMECODE = "00:00:00:00"  # Resolve 기본값은 01:00:00:00
AUDIO_TRACKS = ["메인 소리", "후시녹음", "여분", "효과음", "배경음악"]  # 위(A1) -> 아래


# ---------- 순수 계산 ----------
def video_tracks(spare):
    """아래(V1) -> 위 순서의 비디오 트랙 이름."""
    return ["메인 영상"] + [f"덧붙임 {i}" for i in range(1, spare + 1)] + ["SUBTITLE"]


def pick_fps(clips):
    """clips: [(fps, 프레임 수)] -> 가장 긴 영상의 프레임레이트. 영상이 없으면 FALLBACK_FPS."""
    clips = [(f, n) for f, n in clips if f and n]
    return max(clips, key=lambda c: c[1] / c[0])[0] if clips else FALLBACK_FPS


def fps_text(fps):
    """29.97 -> '29.97', 30.0 -> '30'. Resolve 설정값은 문자열이다."""
    return str(int(fps)) if float(fps) == int(fps) else str(fps)


# ---------- Resolve ----------
def connect():
    api = os.environ.setdefault("RESOLVE_SCRIPT_API", "/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting")
    os.environ.setdefault("RESOLVE_SCRIPT_LIB", "/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so")
    sys.path.append(os.path.join(api, "Modules"))
    try:
        import DaVinciResolveScript as dvr
    except ImportError:
        dvr = None
    resolve = dvr and dvr.scriptapp("Resolve")
    if not resolve:
        sys.exit("Resolve에 연결 못 함: Resolve Studio 실행, External scripting=Local, 환경변수 확인")
    return resolve


def video_clip_rates(folder):
    """폴더를 재귀로 돌며 영상 클립의 (fps, 프레임 수)를 모은다."""
    out = []
    for c in folder.GetClipList():
        if "Video" in (c.GetClipProperty("Type") or ""):
            try:
                out.append((float(c.GetClipProperty("FPS")), int(c.GetClipProperty("Frames"))))
            except (TypeError, ValueError):
                pass
    for sub in folder.GetSubFolderList():
        out += video_clip_rates(sub)
    return out


def count_clips(folder):
    return len(folder.GetClipList()) + sum(count_clips(s) for s in folder.GetSubFolderList())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folder", help="import할 폴더")
    ap.add_argument("--name", help="프로젝트 이름. 없으면 폴더 이름")
    ap.add_argument("--fps", type=float, help="없으면 가장 긴 영상의 프레임레이트")
    ap.add_argument("--spare-video", type=int, default=3, help="메인 영상 위 덧붙임 트랙 수")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.folder or not os.path.isdir(a.folder):
        sys.exit(f"폴더 없음: {a.folder}")
    if a.spare_video < 0 or (a.fps is not None and a.fps <= 0):
        ap.error("--spare-video는 0 이상, --fps는 0보다 커야 한다")
    folder = os.path.abspath(a.folder)
    name = a.name or os.path.basename(folder)
    vnames = video_tracks(a.spare_video)

    print(f"프로젝트: {name}\n폴더: {folder}\n해상도: {WIDTH}x{HEIGHT}")
    print("비디오(위 -> 아래): " + ", ".join(f"V{i} {n}" for i, n in reversed(list(enumerate(vnames, 1)))))
    print("오디오(위 -> 아래): " + ", ".join(f"A{i} {n}" for i, n in enumerate(AUDIO_TRACKS, 1)))
    if a.dry_run:
        return

    resolve = connect()
    pm = resolve.GetProjectManager()
    current = pm.GetCurrentProject()
    if name in pm.GetProjectListInCurrentFolder() or (current and current.GetName() == name):
        sys.exit(f"같은 이름의 프로젝트가 있음: {name}. 다른 이름을 --name으로 준다")
    if current and current.IsRenderingInProgress():
        sys.exit("렌더 중에는 프로젝트를 만들 수 없음. 렌더가 끝난 뒤 다시 실행")
    project = pm.CreateProject(name)
    if not project:
        sys.exit(f"프로젝트를 만들지 못함: {name}. 열려 있는 프로젝트를 저장하고 대화상자를 닫은 뒤 다시 실행")

    def need(ok, what):
        """실패한 설정을 알리고 멈춘다. 이미 만든 프로젝트가 남으므로 다시 실행하는 법도 적는다."""
        if not ok:
            sys.exit(f"{what}. 만들다 만 프로젝트 '{name}'이 남았으니 Project Manager에서 지우거나 다른 --name으로 다시 실행")
    need(project.SetSetting("timelineResolutionWidth", WIDTH) and project.SetSetting("timelineResolutionHeight", HEIGHT), "해상도 설정 실패")

    pool = project.GetMediaPool()
    imported = pool.ImportMedia([folder])
    if not imported and any(not f.startswith(".") for _, _, files in os.walk(folder) for f in files):
        print("확인 필요: 폴더에 파일이 있는데 import된 클립이 없다. 지원하지 않는 형식인지, 폴더 접근 권한이 있는지 본다")
    rates = video_clip_rates(pool.GetRootFolder())
    fps = a.fps or pick_fps(rates)
    # 프레임레이트는 타임라인을 만들면 잠기므로 타임라인보다 먼저 정한다
    need(project.SetSetting("timelineFrameRate", fps_text(fps)), f"프레임레이트 {fps_text(fps)}는 Resolve가 받지 않음. --fps로 24·25·29.97·30·60 등을 준다")
    project.SetSetting("limitAudioMeterLUFS", LOUDNESS_LUFS)

    pool.SetCurrentFolder(pool.GetRootFolder())
    tl = pool.CreateEmptyTimeline(name + "-v1")  # 판 번호. 다음 판은 -v2
    need(tl, "타임라인 생성 실패")
    tl.SetStartTimecode(START_TIMECODE)
    while tl.GetTrackCount("video") < len(vnames):
        need(tl.AddTrack("video"), "비디오 트랙 추가 실패")
    while tl.GetTrackCount("audio") < len(AUDIO_TRACKS):
        need(tl.AddTrack("audio", "stereo"), "오디오 트랙 추가 실패")
    for i, n in enumerate(vnames, 1):
        tl.SetTrackName("video", i, n)
    for i, n in enumerate(AUDIO_TRACKS, 1):
        tl.SetTrackName("audio", i, n)
    saved = pm.SaveProject()

    # 만든 것을 다시 읽어 보고한다
    got_v = [tl.GetTrackName("video", i) for i in range(1, tl.GetTrackCount("video") + 1)]
    got_a = [tl.GetTrackName("audio", i) for i in range(1, tl.GetTrackCount("audio") + 1)]
    print("\n| 항목 | 값 |\n|---|---|")
    print(f"| 프로젝트 | {project.GetName()} |")
    print(f"| 해상도 | {project.GetSetting('timelineResolutionWidth')}x{project.GetSetting('timelineResolutionHeight')} |")
    print(f"| 프레임레이트 | {project.GetSetting('timelineFrameRate')} ({'지정' if a.fps else '가장 긴 영상' if rates else '영상 없음, 기본값'}) |")
    print(f"| import한 클립 | {count_clips(pool.GetRootFolder()) - 1} |")  # 타임라인 1개 제외
    print(f"| 타임라인 | {tl.GetName()} |")
    print(f"| 타임라인 시작 | {tl.GetStartTimecode()} |")
    print(f"| 라우드니스 기준 | {project.GetSetting('limitAudioMeterLUFS')} LUFS |")
    print(f"| 비디오 트랙 | {', '.join(got_v)} |")
    print(f"| 오디오 트랙 | {', '.join(got_a)} |")
    if not saved:
        sys.exit("저장 실패: Resolve의 대화상자를 닫고 직접 저장한다. 저장하지 않고 닫으면 프로젝트가 사라진다")
    if got_v != vnames or got_a != AUDIO_TRACKS:
        sys.exit("트랙 이름이 계획과 다름")
    if tl.GetStartTimecode() != START_TIMECODE or str(project.GetSetting("limitAudioMeterLUFS")) != LOUDNESS_LUFS:
        sys.exit("타임라인 시작 또는 라우드니스 기준이 계획과 다름")


def selftest():
    assert video_tracks(3) == ["메인 영상", "덧붙임 1", "덧붙임 2", "덧붙임 3", "SUBTITLE"]
    assert video_tracks(0) == ["메인 영상", "SUBTITLE"]
    assert AUDIO_TRACKS[0] == "메인 소리" and AUDIO_TRACKS[-2:] == ["효과음", "배경음악"]
    assert pick_fps([(24.0, 480), (60.0, 36000), (30.0, 9000)]) == 60.0  # 20초, 600초, 300초
    assert pick_fps([]) == FALLBACK_FPS and pick_fps([(0.0, 10)]) == FALLBACK_FPS
    assert fps_text(30.0) == "30" and fps_text(29.97) == "29.97"
    print("selftest ok")


if __name__ == "__main__":
    main()
