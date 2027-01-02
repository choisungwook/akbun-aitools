// 예시 장면(6초). 같은 요청이 두 번 오면 두 번째는 저장한 답을 꺼낸다
// 요청, 답, 캐시는 이름만으로 통하므로 글자로만 쓴다. 네모는 안에서 일이 일어나는 서버 하나뿐이다
const film = t => {
  const second = t > 3.2, a = second ? 3.2 : .3, g = second ? 4 : 1.9;
  txt(960, 150, second ? '두 번째 요청' : '첫 번째 요청', 110, { o: fade(t, a) });
  block(760, 380, 340, 260);
  txt(930, 530, '서버', 84);
  txt(360, 538, '요청', 84, { o: fade(t, a + .2) });
  arrow(470, 510, 720, 510, { p: fade(t, a + .5), o: fade(t, a + .5) });
  const [from, to] = second ? [790, 665] : [665, 790];
  arrow(930, from, 930, to, { c: C.GOLD, w: LN.emphasis, p: fade(t, g), o: fade(t, g) });
  txt(930, 880, '캐시', 84, { c: C.GOLD, o: fade(t, 2.3) });
  // 처음 답은 새로 만든 것, 두 번째 답은 저장한 것을 꺼낸 것이다
  const answer = second ? C.GOLD : C.TEAL;
  arrow(1190, 510, 1440, 510, { c: answer, p: fade(t, a + 1.5), o: fade(t, a + 1.5) });
  txt(1530, 538, '답', 84, { c: answer, o: fade(t, a + 1.8) });
};
