# 요청이 프로그램 안에서 역직렬화 → 검증 → handle() → 직렬화를 지난다.
# 검증 코드는 Smithy 모델에서 나오고 handle()만 emulator가 직접 구현했다 → 같은 요청이라도 AWS와 같지 않다.
s = Scene("collage-handle", 29.3, seed=9, layout="close",
          words=["역직렬화", "검증", "직렬화"],  # 사용자가 준 구조도의 단계 이름
          intent="handle()만 emulator가 따로 구현해 AWS와 같지 않다",
          narration="실제로 요청을 받아서 뭘 할지는 aws-emulator 프로그램이 정합니다. Smithy 모델을 보고 operation마다 handle 함수를 직접 구현해 뒀습니다. 여기가 핵심입니다. 인터페이스는 같아도 구현은 AWS가 아니라 emulator가 따로 만든 겁니다. 그래서 AWS의 실제 동작과 emulator의 동작은 같지 않습니다.",
          frames=[(2.4, "env", "요청 봉투가 프로그램 첫 칸으로 간다"),
                  (7.4, "model", "Smithy 모델에서 검증 칸으로 점선 화살표"),
                  (13.2, "ha", "점선 칸의 handle()에 동그라미"),
                  (27.8, "neq", "같은 요청이 AWS와 emulator로 갈라져 ≠")])
Y = 640
s.sheet("zone", 1520, 540, 1010, Y + 20, 2.8, out=15.4)
s.icon("proc", "process", 100, 320, 420, 2.8, how="pop", out=15.4, z=1)
s.tape("zone-cap", "aws-emulator 프로그램", 1180, 420, 2.9, out=15.4, size=46)
for i, (k, txt, x) in enumerate([("de", "역직렬화", 400), ("va", "검증", 760), ("ha", None, 1120), ("se", "직렬화", 1480)]):
    s.sheet(k, 220, 130, x, Y + 60, 3.3 + i * 0.35, how="slap", tint="#ece9e0", rot=0, z=0, dashed=(k == "ha"), out=None if k == "ha" else 15.4)
    if txt:
        s.tape(k + "-t", txt, x, Y + 60, 3.4 + i * 0.35, out=15.4, size=40)
for a, b, t in [("de", "va", 4.0), ("va", "ha", 4.3), ("ha", "se", 4.6)]:
    s.arrow(a + b, a, b, t, out=15.4, w=10)
s.photo("env", "assets/envelope.png", 150, 130, Y + 60, 0.6, how="left", out=15.4)
s.tape("env-t", "요청", 130, Y - 50, 0.8, out=15.4)
s.arrow("in", "env", "de", 2.2, out=15.4, w=10)
s.photo("model", "assets/form-sheet.png", 170, 760, 230, 6.2, rot=-3)
s.tape("model-t", "Smithy 모델", 980, 200, 6.3, out=13.8)
s.arrow("gen", "model", "va", 7.0, dash=True, out=15.4)
s.disc("ha-disc", 150, 1120, Y + 60, 10.15, z=1)
s.tape("ha-t", "handle()", 1120, Y + 60, 10.15, size=50, z=2)
s.ring("ha-ring", "ha", 12.95, out=15.0)
# 비교: 같은 요청이 AWS와 emulator로 간다. Smithy 모델을 보고 구현한 건 emulator 쪽뿐이다.
s.move("model", 15.6, 1.0, x=1730, y=360, s=0.85)
s.tape("model-t2", "Smithy 모델", 1730, 190, 16.2)
s.photo("env2", "assets/envelope.png", 150, 930, 300, 16.0, how="pop")
s.tape("env2-t", "같은 요청", 930, 180, 16.2)
s.big("aws", "AWS", 470, 640, 17.3, size=170)
s.tape("aws-t", "AWS 실제 동작", 470, 800, 17.9)
for k in ("ha", "ha-disc", "ha-t"):
    s.move(k, 15.6, 1.0, x=1400, y=850)
s.icon("emu", "process", 200, 1400, 630, 19.3)
s.tape("emu-t", "emulator가 따로 구현", 1400, 965, 20.9)
s.arrow("from-model", "model", "emu", 20.9, dash=True)
s.arrow("to-aws", "env2", "aws", 23.1)
s.arrow("to-emu", "env2", "emu", 24.9)
s.neq("neq", 930, 640, 27.1)
s.tape("neq-t", "같지 않음", 930, 790, 27.3, size=52)
s.cam((0, 420, 640, 1.45), (2.6, 520, 640, 1.35), (4.8, 960, 600, 1.02), (8.0, 960, 600, 1.05), (9.6, 1000, 560, 1.25), (12.9, 1020, 560, 1.3),
      (14.4, 960, 660, 1.4), (15.2, 960, 660, 1.4), (16.8, 960, 540, 1.0), (29.3, 960, 560, 1.05))
