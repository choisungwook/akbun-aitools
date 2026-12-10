# Paste into the DaVinci Resolve MCP `run_script` after filling the parameter block.
# Puts each role stem from `sound_mix.py render` on its own named audio track, starting at the timeline start.
# VIDEO set: new timeline from that picture (video only). VIDEO None: duplicate the current timeline and add the
# stems to the copy, so the original edit is never touched.

# Parameters
TIMELINE_NAME = 'sound design v1'
VIDEO = None  # '/abs/path/picture.mp4'
STEMS = {  # role -> absolute stem path, in track order
    'score': '/abs/out/stems/score.wav',
}

project = resolve.GetProjectManager().GetCurrentProject()  # noqa: F821  Resolve MCP run_script injects resolve
pool = project.GetMediaPool()
names = [project.GetTimelineByIndex(i).GetName() for i in range(1, project.GetTimelineCount() + 1)]
assert TIMELINE_NAME not in names, f'A timeline named {TIMELINE_NAME} already exists'

paths = ([VIDEO] if VIDEO else []) + list(STEMS.values())


def all_clips(folder):
    clips = list(folder.GetClipList())
    for sub in folder.GetSubFolderList():
        clips += all_clips(sub)
    return clips


# ImportMedia skips files already in the pool (a v2 rendered to the same paths), so reuse those items
by_path = {c.GetClipProperty('File Path'): c for c in all_clips(pool.GetRootFolder())}
new = [p for p in paths if p not in by_path]
if new:
    by_path.update({it.GetClipProperty('File Path'): it for it in pool.ImportMedia(new)})
missing = [p for p in paths if p not in by_path]
assert not missing, f'Not imported: {missing}'

if VIDEO:
    tl = pool.CreateEmptyTimeline(TIMELINE_NAME)
    assert tl and project.SetCurrentTimeline(tl), 'Could not create the timeline'
    assert pool.AppendToTimeline([{'mediaPoolItem': by_path[VIDEO], 'mediaType': 1}]), 'Picture not placed'
else:
    tl = project.GetCurrentTimeline().DuplicateTimeline(TIMELINE_NAME)
    assert tl and project.SetCurrentTimeline(tl), 'Could not duplicate the current timeline'

first = tl.GetTrackCount('audio') + 1 if not VIDEO else 1
start = tl.GetStartFrame()
placed = {}
for k, (role, path) in enumerate(STEMS.items(), start=first):
    while tl.GetTrackCount('audio') < k:
        tl.AddTrack('audio', 'stereo')
    tl.SetTrackName('audio', k, role)
    item = pool.AppendToTimeline([{'mediaPoolItem': by_path[path], 'trackIndex': k, 'recordFrame': start,
                                   'mediaType': 2}])
    assert item, f'{role} not placed'
    placed[role] = (k, item[0].GetStart(), item[0].GetDuration())
result = {'timeline': tl.GetName(), 'tracks': placed}
