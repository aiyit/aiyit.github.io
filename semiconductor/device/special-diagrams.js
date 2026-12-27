const esc = value => String(value).replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
const txt = (x,y,text,size=10,color='#d9e8ed',anchor='middle') => {
  const scale=text.length>20?1:text.length>12?1.3:2;
  return `<text class="diagram-label" style="--diagram-size:${size}px;--diagram-mobile-scale:${scale}" x="${x}" y="${y}" fill="${color}" font-size="${size}" text-anchor="${anchor}" font-family="Inter, sans-serif">${esc(text)}</text>`;
};
const arrow = (x1,y1,x2,y2,color='#19b5a5',width=2) => `<path d="M${x1} ${y1}L${x2} ${y2}" fill="none" stroke="${color}" stroke-width="${width}" marker-end="url(#sd-arrow)"/>`;
const frame = (lesson, body) => `<svg class="diagram" viewBox="0 0 740 260" role="img" aria-label="${esc(lesson.title)} 주제 맞춤 개념 그림"><defs><pattern id="sd-grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#19364c" stroke-width=".6"/></pattern><marker id="sd-arrow" markerWidth="8" markerHeight="8" refX="6.5" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#19b5a5"/></marker><marker id="sd-gold" markerWidth="8" markerHeight="8" refX="6.5" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#f1c56b"/></marker></defs><rect width="740" height="260" fill="#0b2032"/><rect width="740" height="260" fill="url(#sd-grid)"/>${body}</svg>`;

const diode = (x,y,angle,label,color='#71e0cc') => `<g transform="translate(${x} ${y}) rotate(${angle})"><path d="M-24 0H-10M10 0H24" fill="none" stroke="#7894a5" stroke-width="1.5"/><path d="M-10 -8L8 0L-10 8Z" fill="#19b5a5" stroke="#9be7dc" stroke-width="1"/><path d="M8 -10V10" stroke="#f1c56b" stroke-width="2"/></g>${txt(x,y-15,label,8,color)}`;

const diagrams = {
  'm2-l4': lesson => frame(lesson, `
    ${txt(370,28,'과잉 운반자 농도와 시간',13,'#71e0cc')}
    <path d="M92 52V207H665" fill="none" stroke="#7894a5" stroke-width="1.5"/>
    ${txt(85,60,'과잉 운반자 농도',9,'#d9e8ed','start')}${txt(665,225,'시간 t →',9,'#d9e8ed','end')}
    <path d="M105 77C145 145 190 180 285 191S475 195 650 195" fill="none" stroke="#d28be7" stroke-width="3"/>
    <path d="M105 77C180 104 250 145 340 169S510 190 650 195" fill="none" stroke="#71e0cc" stroke-width="3"/>
    ${txt(205,172,'짧은 수명 τ',9,'#d28be7')}${txt(480,151,'긴 수명 τ',9,'#71e0cc')}
    ${txt(370,250,'생성 중단 후 재결합으로 과잉 운반자가 감소',9,'#8eaab9')}`),

  'm2-l1': lesson => frame(lesson, `
    ${txt(370,28,'전기장에 따른 전자와 정공의 이동',13,'#71e0cc')}
    <rect x="75" y="53" width="590" height="144" rx="5" fill="#10283b" stroke="#35566d"/>
    ${txt(370,76,'전기장 E',10,'#f1c56b')}${arrow(270,89,470,89,'#f1c56b',2.5)}
    <circle cx="220" cy="132" r="17" fill="#85cbe8"/>${txt(220,136,'e⁻',10,'#092032')}
    ${arrow(205,163,105,163,'#85cbe8',2.5)}${txt(155,184,'전자 이동: 왼쪽',9,'#85cbe8')}
    <circle cx="520" cy="132" r="17" fill="#71e0cc"/>${txt(520,136,'h⁺',10,'#092032')}
    ${arrow(540,163,640,163,'#71e0cc',2.5)}${txt(590,184,'정공 이동: 오른쪽',9,'#71e0cc')}
    ${arrow(275,222,465,222,'#f1c56b',2.5)}
    ${txt(370,247,'관습적 전류는 전기장 E와 같은 방향',9,'#d9e8ed')}`),

  'm1-l5': lesson => frame(lesson, `
    ${txt(370,28,'도핑에 따른 페르미 준위의 위치',13,'#71e0cc')}
    ${[95,295,495].map((x,i)=>`<rect x="${x}" y="48" width="150" height="164" rx="3" fill="#10283b" stroke="#35566d"/>
      ${txt(x+75,66,i===0?'고유 반도체':i===1?'n형 반도체':'p형 반도체',10,'#d9e8ed')}
      <path d="M${x+16} 91H${x+134}" stroke="#85cbe8" stroke-width="2.5"/>
      <path d="M${x+16} 183H${x+134}" stroke="#71e0cc" stroke-width="2.5"/>
      <path d="M${x+16} ${i===0?137:i===1?105:169}H${x+134}" stroke="#f1c56b" stroke-width="2.5" stroke-dasharray="5 3"/>
      ${txt(x+75,86,'EC',8,'#85cbe8')}
      ${txt(x+75,201,'EV',8,'#71e0cc')}
      ${txt(x+75,i===0?130:i===1?99:163,'EF',8,'#f1c56b')}
      ${txt(x+75,229,i===0?'중간 부근':i===1?'전도대 가까이':'가전자대 가까이',8,'#a8bfcb')}`).join('')}
    ${txt(370,250,'페르미 준위의 위치가 평형 운반자 농도를 결정',9,'#8eaab9')}`),

  'm1-l1': lesson => frame(lesson, `
    ${txt(185,42,'규칙적인 실리콘 결합',13,'#71e0cc')}${txt(185,65,'결합을 이루는 전자들',9,'#94adbb')}
    <path d="M110 112H260M110 173H260M145 86V199M220 86V199" stroke="#58788e" stroke-width="2"/>
    ${[[145,112],[220,112],[145,173],[220,173]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="20" fill="#173b54" stroke="#4b7187"/><text x="${x}" y="${y+4}" fill="#d9e8ed" font-size="10" text-anchor="middle">Si</text>`).join('')}
    <circle cx="182" cy="111" r="4" fill="#f1c56b"/><circle cx="182" cy="174" r="4" fill="#f1c56b"/><circle cx="145" cy="142" r="4" fill="#f1c56b"/><circle cx="220" cy="142" r="4" fill="#f1c56b"/>
    <path d="M329 57V215" stroke="#34556b" stroke-width="1.5" stroke-dasharray="4 5"/>
    ${txt(525,42,'열·빛으로 결합이 끊기면',12,'#71e0cc')}
    <circle cx="435" cy="135" r="30" fill="#173b54" stroke="#4b7187"/><text x="435" y="139" fill="#d9e8ed" font-size="10" text-anchor="middle">Si</text>
    <path d="M435 105V77M465 135H523" stroke="#58788e" stroke-width="2"/><circle cx="435" cy="91" r="5" fill="#f1c56b"/>
    <circle cx="484" cy="135" r="13" fill="#145b61" stroke="#19b5a5"/><text x="484" y="139" fill="#e9faf8" font-size="10" text-anchor="middle">e⁻</text>
    <circle cx="465" cy="135" r="12" fill="none" stroke="#d28be7" stroke-width="2" stroke-dasharray="3 3"/><text x="465" y="139" fill="#ead9ef" font-size="9" text-anchor="middle">h⁺</text>
    ${arrow(499,135,563,135)}${arrow(545,184,481,184,'#d28be7')}
    ${txt(596,130,'전자 이동',9,'#71e0cc')}${txt(596,181,'정공 이동',9,'#d9afe7')}${txt(370,239,'같은 전기장 아래에서 전자와 정공은 서로 반대 방향으로 이동합니다.',9,'#8eaab9')}`),

  'm1-l4': lesson => frame(lesson, `
    ${txt(190,36,'n형 · 도너가 전자를 내놓음',12,'#71e0cc')}${txt(548,36,'p형 · 억셉터가 전자를 받음',12,'#d9afe7')}
    <path d="M70 52V210H348M390 52V210H668" fill="none" stroke="#45657a"/>
    <path d="M90 81H325M90 182H325M410 81H645M410 182H645" stroke="#668ba0" stroke-width="2"/>
    ${txt(96,75,'전도대 EC',9,'#85cbe8','start')}${txt(96,198,'가전자대 EV',9,'#71e0cc','start')}
    <path d="M100 108H325" stroke="#f1c56b" stroke-dasharray="4 4"/><path d="M100 121H325" stroke="#d28be7" stroke-width="2"/>
    ${txt(207,103,'도너 준위 ED',9,'#f1c56b')}${txt(207,137,'EF · EC 쪽으로 이동',9,'#e3b7ed')}
    ${txt(416,75,'전도대 EC',9,'#85cbe8','start')}${txt(416,198,'가전자대 EV',9,'#71e0cc','start')}
    <path d="M420 157H645" stroke="#f1c56b" stroke-dasharray="4 4"/><path d="M420 169H645" stroke="#d28be7" stroke-width="2"/>
    ${txt(532,151,'억셉터 준위 EA',9,'#f1c56b')}${txt(532,185,'EF · EV 쪽으로 이동',9,'#e3b7ed')}
    ${arrow(287,108,287,84,'#f1c56b')}${arrow(445,145,445,165,'#f1c56b')}
    ${txt(190,225,'다수 운반자: 전자',10,'#85cbe8')}${txt(548,225,'다수 운반자: 정공',10,'#d9afe7')}`),

  'm2-l2': lesson => frame(lesson, `
    ${txt(370,30,'농도 차이에 의한 확산',13,'#71e0cc')}
    <rect x="92" y="62" width="556" height="62" rx="4" fill="#173b54" stroke="#355c74"/>
    <rect x="93" y="63" width="285" height="60" rx="4" fill="#256078"/><rect x="378" y="63" width="269" height="60" fill="#162f46"/>
    ${txt(230,86,'고농도 영역',11,'#e7f2f4')}${txt(510,86,'저농도 영역',11,'#a8c1ce')}
    ${[125,165,205,245,285,325,365,405,445,485,525,565,605].map((x,i)=>`<circle cx="${x}" cy="${105+(i%2)*8}" r="4.5" fill="${i<7?'#f1c56b':'#829dad'}"/>`).join('')}
    ${arrow(205,157,535,157,'#f1c56b',2.5)}
    ${txt(370,148,'확산: 운반자가 많은 곳에서 적은 곳으로',10,'#f1c56b')}
    ${arrow(535,202,205,202,'#d28be7',2)}
    ${txt(370,222,'드리프트 방향은 전기장과 운반자 부호에 따라 결정',9,'#d9afe7')}
    ${txt(370,250,'확산과 드리프트는 동시에 일어날 수 있다',9,'#8eaab9')}`),
  'm2-l3': lesson => frame(lesson, `
    ${txt(370,28,'관찰 영역의 운반자 수 변화',13,'#71e0cc')}
    <rect x="265" y="82" width="210" height="108" rx="4" fill="#153b54" stroke="#5c8298" stroke-width="1.5"/>
    ${txt(370,126,'관찰 영역',12,'#d9e8ed')}${txt(370,149,'전자·정공의 수',10,'#9fc0ce')}
    ${arrow(70,135,245,135,'#19b5a5',2.5)}${txt(155,121,'유입 (+)',10,'#71e0cc')}
    ${arrow(495,135,670,135,'#f1c56b',2.5)}${txt(585,121,'유출 (−)',10,'#f1c56b')}
    ${arrow(370,68,370,40,'#19b5a5',2.5)}${txt(370,57,'생성 G (+)',9,'#71e0cc')}
    ${arrow(370,203,370,231,'#d28be7',2.5)}${txt(370,249,'재결합 R (−)',9,'#d9afe7')}
    ${txt(370,178,'ΔN = 유입 − 유출 + G − R',10,'#dcecf0')}`),
  'm2-l5': lesson => frame(lesson, `
    ${txt(185,28,'산란과 이동도',12,'#d9afe7')}${txt(555,28,'운반자 농도와 전도도',12,'#71e0cc')}
    <path d="M67 55V195H345M397 55V195H675" fill="none" stroke="#536f82"/>
    ${txt(75,67,'이동도 μ',9,'#d9afe7','start')}${txt(335,213,'산란 증가 →',9,'#8eaab9','end')}
    <path d="M87 78C151 85 184 108 221 138S288 173 327 182" fill="none" stroke="#d28be7" stroke-width="3"/>
    ${txt(535,67,'전도도 σ',9,'#71e0cc')}${txt(665,213,'농도 증가 →',9,'#8eaab9','end')}
    <path d="M418 180C465 153 496 125 533 103S602 76 653 68" fill="none" stroke="#19b5a5" stroke-width="3"/>
    ${txt(370,239,'σ = q(nμₙ + pμₚ)',12,'#f1c56b')}
    ${txt(370,257,'실제 전도도는 운반자 농도와 이동도를 함께 고려',8,'#8eaab9')}`),
  'm3-l1': lesson => frame(lesson, `
    ${txt(184,36,'① 접합의 전하와 내부 전계',12,'#71e0cc')}${txt(551,36,'② 평형 에너지 밴드',12,'#d9afe7')}
    <rect x="45" y="55" width="284" height="156" fill="#10283b" stroke="#31536b"/><rect x="62" y="83" width="101" height="87" fill="#315e78"/><rect x="163" y="83" width="79" height="87" fill="#76537d"/><rect x="242" y="83" width="70" height="87" fill="#1d536c"/>
    ${txt(112,119,'p형',13,'#e8f0f3')}${txt(201,119,'공핍층',9,'#f1e7f2')}${txt(277,119,'n형',13,'#e8f0f3')}
    ${txt(180,145,'− − −',10,'#d5b7e2')}${txt(222,145,'+ + +',10,'#b5d9e4')}
    <path d="M235 190H167" fill="none" stroke="#f1c56b" stroke-width="2" marker-end="url(#sd-gold)"/>${txt(202,205,'전계 n → p',9,'#f1c56b')}
    <path d="M369 55V211" stroke="#31536b"/>
    <path d="M405 82H696M405 190H696" stroke="#36576e"/>
    <path d="M415 98C478 98 486 135 528 140S628 140 687 140" fill="none" stroke="#85cbe8" stroke-width="2.5"/>
    <path d="M415 164C478 164 486 184 528 188S628 188 687 188" fill="none" stroke="#71e0cc" stroke-width="2.5"/>
    <path d="M415 145H688" stroke="#d28be7" stroke-width="1.7" stroke-dasharray="5 4"/>
    ${txt(417,75,'p측',9,'#dcecf0','start')}${txt(685,75,'n측',9,'#dcecf0','end')}${txt(680,124,'EC',8,'#85cbe8','end')}${txt(680,160,'EF',8,'#d9afe7','end')}${txt(680,201,'EV',8,'#71e0cc','end')}
    ${txt(370,239,'공핍층의 고정 전하가 만든 전계가 확산을 막아 평형을 이룹니다.',9,'#8eaab9')}`),

  'm3-l2': lesson => frame(lesson, `
    ${txt(370,36,'접합을 사이에 둔 고정 전하',13,'#71e0cc')}
    <rect x="92" y="66" width="188" height="133" fill="#315e78"/><rect x="280" y="66" width="180" height="133" fill="#76537d"/><rect x="460" y="66" width="188" height="133" fill="#1d536c"/>
    ${txt(184,104,'p형',13,'#e8f0f3')}${txt(370,104,'공핍층',12,'#f1e7f2')}${txt(554,104,'n형',13,'#e8f0f3')}
    ${txt(325,137,'−  −  −',11,'#d5b7e2')}${txt(415,137,'+  +  +',11,'#b5d9e4')}
    <path d="M370 66V199" stroke="#f1e7f2" stroke-width="1" stroke-dasharray="3 4"/>
    <path d="M440 165H300" fill="none" stroke="#f1c56b" stroke-width="2.5" marker-end="url(#sd-gold)"/>
    ${txt(370,185,'전기장: 양전하(n측) → 음전하(p측)',9,'#f1c56b')}
    <path d="M280 214H370M280 208V220M370 208V220" fill="none" stroke="#dcecf0" stroke-width="1.2"/>
    <path d="M370 214H460M460 208V220" fill="none" stroke="#dcecf0" stroke-width="1.2"/>
    ${txt(325,232,'공핍폭 xₚ',9,'#dcecf0')}${txt(415,232,'공핍폭 xₙ',9,'#dcecf0')}
    ${txt(370,245,'양쪽의 전체 고정 전하량이 서로 균형을 이룹니다.',9,'#8eaab9')}`),

  'm3-l3': lesson => frame(lesson, `
    ${txt(146,36,'열평형',12,'#c9dce3')}${txt(370,36,'순방향',12,'#71e0cc')}${txt(594,36,'역방향',12,'#d9afe7')}
    ${[53,276,499].map(x=>`<rect x="${x}" y="50" width="188" height="165" fill="#10283b" stroke="#31536b"/>`).join('')}
    ${[53,276,499].map((x,i)=>{
      const depW=i===1?26:i===2?64:44, depX=x+94-depW/2;
      const pY=i===1?134:151, nY=i===1?96:i===2?66:83;
      return `<rect x="${depX}" y="50" width="${depW}" height="165" fill="#76537d" opacity="0.45"/>
      ${txt(x+18,74,'p',9,'#d9afe7','start')}${txt(x+170,74,'n',9,'#85cbe8','end')}
      ${i===1?txt(x+18,92,'+ 단자',8,'#f1c56b','start')+txt(x+170,92,'− 단자',8,'#f1c56b','end'):i===2?txt(x+18,92,'− 단자',8,'#f1c56b','start')+txt(x+170,92,'+ 단자',8,'#f1c56b','end'):''}
      <path d="M${x+20} ${pY}H${x+73}C${x+92} ${pY} ${x+97} ${nY} ${x+119} ${nY}H${x+169}" fill="none" stroke="#85cbe8" stroke-width="2.5"/>
      <path d="M${x+20} ${pY+50}H${x+73}C${x+92} ${pY+50} ${x+97} ${nY+50} ${x+119} ${nY+50}H${x+169}" fill="none" stroke="#71e0cc" stroke-width="2.5"/>
      <path d="M${x+84} ${nY}V${i===1?122:174}" stroke="#f1c56b" stroke-width="1.5" stroke-dasharray="4 3"/>
      ${txt(x+136,i===1?113:i===2?84:98,i===1?'장벽 낮음':i===2?'장벽 더 높음':'장벽 높음',8,'#f1c56b')}
      ${txt(x+94,208,i===1?'공핍층 좁음':i===2?'공핍층 넓음':'공핍층',8,'#d5b7e2')}
      ${i===1?arrow(x+70,162,x+129,162,'#f1c56b',1.8):''}`}).join('')}
    ${txt(370,239,'순방향은 장벽·공핍층을 줄이고, 역방향은 장벽·공핍층을 키웁니다.',9,'#8eaab9')}`),

  'm3-l4': lesson => frame(lesson, `
    ${txt(370,32,'다이오드 전류-전압 특성',13,'#71e0cc')}
    <path d="M112 151H654M370 45V215" fill="none" stroke="#a2bac7" stroke-width="1.5"/>
    ${txt(382,52,'전류 ID',9,'#dcecf0','start')}${txt(654,169,'전압 VD',9,'#dcecf0','end')}
    <path d="M126 160H365" fill="none" stroke="#d28be7" stroke-width="2.5"/>
    <path d="M370 151C388 151 393 142 401 127S417 82 434 57S475 34 540 24" fill="none" stroke="#19b5a5" stroke-width="3"/>
    ${txt(206,181,'역방향: 작은 포화 전류 −IS',9,'#d9afe7')}${txt(491,73,'순방향: 전류가 빠르게 증가',9,'#71e0cc')}
    ${txt(370,238,'그림은 개념도이며 실제 전류 크기는 소자와 온도에 따라 달라집니다.',9,'#8eaab9')}`),

  'm3-l5': lesson => frame(lesson, `
    ${txt(190,34,'역전압이 커지면 접합 용량 감소',11,'#71e0cc')}${txt(553,34,'전환 직후 잠깐 흐르는 역회복 전류',11,'#d9afe7')}
    <path d="M65 57V205H350M397 57V205H682" fill="none" stroke="#536f82"/>
    ${txt(73,68,'Cj',9,'#71e0cc','start')}${txt(345,221,'역전압 VR →',9,'#8eaab9','end')}
    <path d="M91 82C145 88 183 106 219 139S282 178 330 188" fill="none" stroke="#19b5a5" stroke-width="3"/>
    ${txt(540,68,'전류 ID',9,'#d9afe7')}${txt(677,221,'시간 t →',9,'#8eaab9','end')}
    <path d="M397 116H682" fill="none" stroke="#a2bac7" stroke-width="1.2" stroke-dasharray="5 4"/>
    ${txt(402,110,'0 전류',8,'#a2bac7','start')}
    <path d="M416 103H481C500 103 501 185 525 188C550 191 557 116 584 116H661" fill="none" stroke="#d28be7" stroke-width="3"/>
    <path d="M481 74V197" stroke="#f1c56b" stroke-dasharray="4 4"/><path d="M481 87V185" stroke="#f1c56b" stroke-width="1.5" marker-end="url(#sd-gold)"/>
    ${txt(505,81,'전압 전환',8,'#f1c56b','start')}${txt(540,207,'역회복 구간: 저장 전하 제거',8,'#d9afe7')}
    ${txt(370,244,'공핍층이 넓어지면 용량이 줄고, 저장 전하가 빠진 뒤 차단됩니다.',9,'#8eaab9')}`),

  'm4-l1': lesson => frame(lesson, `
    ${txt(370,29,'브리지 다이오드가 양쪽 반주기를 같은 방향으로 보냅니다',11,'#71e0cc')}
    <circle cx="128" cy="128" r="22" fill="#10283b" stroke="#f1c56b" stroke-width="1.5"/><text x="128" y="134" fill="#f1c56b" font-size="19" text-anchor="middle">~</text>
    <path d="M150 128H223M106 128H75V50H517V128" fill="none" stroke="#7894a5" stroke-width="1.4"/>
    <path d="M223 128L271 106M320 86L370 66M517 128L469 106M420 86L370 66M370 198L320 174M271 154L223 128M370 198L420 174M469 154L517 128" fill="none" stroke="#7894a5" stroke-width="1.4"/>
    ${diode(295,96,-24,'D1','#f1c56b')}${diode(445,96,-156,'D2','#d9afe7')}${diode(295,164,-156,'D3','#d9afe7')}${diode(445,164,-24,'D4','#f1c56b')}
    <path d="M370 66H560V84M560 174V198M370 198H560M370 66H620V112M620 132V198H560" fill="none" stroke="#7894a5" stroke-width="1.5"/>
    <path d="M560 84L550 95L570 107L550 119L570 131L550 143L560 174" fill="none" stroke="#19b5a5" stroke-width="1.8"/>
    ${txt(576,125,'R부하',8,'#dcecf0','start')}
    <path d="M609 116H631M609 128H631" stroke="#71e0cc" stroke-width="2"/>
    ${txt(620,108,'C',8,'#71e0cc')}${txt(637,74,'+',9,'#71e0cc')}${txt(637,199,'−',9,'#71e0cc')}
    ${txt(223,116,'AC',8,'#f1c56b')}${txt(517,116,'AC',8,'#f1c56b')}
    ${txt(370,57,'정류 출력 +',8,'#71e0cc')}${txt(370,216,'정류 출력 −',8,'#71e0cc')}
    ${txt(292,69,'+반주기: D1 · D4 도통',8,'#f1c56b')}${txt(296,190,'−반주기: D2 · D3 도통',8,'#d9afe7')}
    <path d="M88 231H339M389 231H648" stroke="#536f82" stroke-width="1"/>
    <path d="M95 231Q109 197 123 231Q137 197 151 231Q165 197 179 231Q193 197 207 231Q221 197 235 231Q249 197 263 231Q277 197 291 231Q305 197 319 231Q330 207 339 231" fill="none" stroke="#f1c56b" stroke-width="1.6"/>
    <path d="M395 211Q408 211 416 218Q426 226 440 216Q452 210 464 217Q476 224 490 215Q502 210 514 217Q526 223 540 215Q552 210 564 216Q576 222 590 215Q606 210 640 214" fill="none" stroke="#19b5a5" stroke-width="2"/>
    ${txt(210,251,'커패시터 전: 전파 정류',8,'#f1c56b')}${txt(518,251,'커패시터 후: 잔물결',8,'#71e0cc')}`),

'm4-l2': lesson => frame(lesson, `
    ${txt(370,29,'제너 다이오드: 역방향 항복으로 전압을 유지',12,'#71e0cc')}
    <circle cx="150" cy="136" r="22" fill="#10283b" stroke="#f1c56b" stroke-width="1.5"/>${txt(150,141,'입력',9,'#f5d78b')}
    <path d="M150 114V67H236M150 158V205H620M318 67H620M620 67V205" fill="none" stroke="#8ba9ba" stroke-width="1.5"/>
    <path d="M237 67L246 56L258 78L270 56L282 78L294 56L306 78L317 67" fill="none" stroke="#19b5a5" stroke-width="1.8"/>
    ${txt(277,46,'직렬 저항 (전류 제한)',9,'#71e0cc')}
    <path d="M450 67V118" stroke="#8ba9ba" stroke-width="1.5"/>
    <path d="M436 122H464M436 122L430 112M464 122L470 112" stroke="#f1c56b" stroke-width="2.2" fill="none"/>
    <path d="M438 148L450 128L462 148Z" fill="#19b5a5" stroke="#9be7dc" stroke-width="1"/>
    <path d="M450 148V205" stroke="#8ba9ba" stroke-width="1.5"/>
    ${txt(450,106,'제너 (역방향)',9,'#d8e9ed')}${txt(492,126,'캐소드',8,'#f1c56b','start')}${txt(492,146,'애노드',8,'#71e0cc','start')}
    <path d="M560 67V92M560 92L549 103L571 115L549 127L571 139L549 151L560 162V205" fill="none" stroke="#19b5a5" stroke-width="1.8"/>
    ${txt(560,52,'부하',9,'#71e0cc')}
    ${txt(632,72,'출력 +',9,'#71e0cc','start')}${txt(632,209,'접지 −',9,'#8eaab9','start')}
    ${txt(370,238,'캐소드가 출력 노드 쪽을 향하는 역방향 연결에서 항복 전압을 유지',9,'#8eaab9')}`),

  'm4-l4': lesson => frame(lesson, `
    ${txt(370,29,'LED: 전자와 정공이 활성층에서 만나 빛을 낸다',12,'#71e0cc')}
    <rect x="220" y="52" width="300" height="52" fill="#315e78" stroke="#4b8297"/>
    <rect x="220" y="104" width="300" height="44" fill="#8b5d36" stroke="#e3ae61" stroke-width="1.5"/>
    <rect x="220" y="148" width="300" height="52" fill="#1d536c" stroke="#4b8297"/>
    ${txt(370,82,'p형 영역',11,'#e6f0f3')}${txt(370,130,'활성층 · 재결합',11,'#fff0d8')}${txt(370,178,'n형 영역',11,'#e6f0f3')}
    <circle cx="320" cy="72" r="10" fill="#d9afe7"/><text x="320" y="76" fill="#0b2032" font-size="9" text-anchor="middle">h⁺</text>
    ${arrow(320,84,320,112,'#d9afe7',2.5)}${txt(300,102,'정공 주입',8,'#d9afe7','end')}
    <circle cx="420" cy="182" r="10" fill="#85cbe8"/><text x="420" y="186" fill="#0b2032" font-size="9" text-anchor="middle">e⁻</text>
    ${arrow(420,170,420,142,'#85cbe8',2.5)}${txt(440,160,'전자 주입',8,'#85cbe8','start')}
    ${arrow(520,126,610,86,'#f1c56b',2.5)}${arrow(520,126,625,126,'#f1c56b',2.5)}${arrow(520,126,610,166,'#f1c56b',2.5)}
    ${txt(640,82,'빛 hν',10,'#f1c56b')}${txt(645,130,'hν',10,'#f1c56b')}${txt(640,176,'hν',10,'#f1c56b')}
    ${txt(150,82,'순방향 +',9,'#d9afe7')}${txt(150,178,'순방향 −',9,'#85cbe8')}
    ${txt(370,238,'광자 에너지는 밴드갭에 가까워 재료가 빛의 색을 정한다',9,'#8eaab9')}`),

  'm4-l3' : lesson => frame(lesson, `
    ${txt(370,34,'쇼트키 접촉: 금속과 n형 반도체 사이의 장벽',12,'#71e0cc')}
    <rect x="82" y="67" width="224" height="118" fill="#45596e" stroke="#8199aa"/><rect x="306" y="67" width="352" height="118" fill="#1c4a63" stroke="#4b8297"/>
    ${txt(194,130,'금속',14,'#e4edf1')}${txt(477,130,'n형 반도체',14,'#d8eef2')}
    <path d="M306 60V194" stroke="#f1c56b" stroke-width="2" stroke-dasharray="4 4"/>${txt(306,211,'계면',9,'#f1c56b')}
    <path d="M92 128H306" stroke="#f1c56b" stroke-width="2" stroke-dasharray="6 4"/>${txt(120,120,'EF (금속)',9,'#f1c56b','start')}
    <path d="M306 95H370C404 95 410 118 440 118H631" fill="none" stroke="#85cbe8" stroke-width="3"/>
    <path d="M306 163H370C404 163 410 186 440 186H631" fill="none" stroke="#71e0cc" stroke-width="2.5"/>
    <path d="M322 95V128" stroke="#f1c56b" stroke-width="1.5" marker-start="url(#sd-gold)" marker-end="url(#sd-gold)"/>
    ${txt(360,106,'장벽 ΦB',9,'#f1c56b','start')}
    ${arrow(553,145,358,145,'#19b5a5',2.5)}${txt(492,157,'순방향 바이어스: 다수 전자가 장벽을 넘어 이동',9,'#71e0cc')}
    ${txt(370,239,'금속-반도체 경계의 장벽이 전류 흐름을 좌우합니다.',9,'#8eaab9')}`),

  'm4-l5': lesson => frame(lesson, `
    ${txt(190,32,'① 빛이 전자·정공을 만듦',11,'#71e0cc')}${txt(552,32,'② 작은 광전류를 출력 전압으로 바꿈',11,'#d9afe7')}
    <rect x="45" y="56" width="300" height="156" fill="#10283b" stroke="#31536b"/>
    <rect x="62" y="91" width="84" height="83" fill="#315e78"/><rect x="146" y="91" width="78" height="83" fill="#76537d"/><rect x="224" y="91" width="103" height="83" fill="#1d536c"/>
    ${txt(104,130,'p형',10,'#e6f0f3')}${txt(185,124,'공핍층',9,'#f1e7f2')}${txt(275,130,'n형',10,'#e6f0f3')}
    ${arrow(185,53,185,82,'#f1c56b',2)}${txt(185,49,'빛 hν',9,'#f1c56b')}
    <circle cx="178" cy="140" r="7" fill="#85cbe8"/><text x="178" y="144" fill="#0b2032" font-size="9" text-anchor="middle">e⁻</text>
    <circle cx="198" cy="154" r="7" fill="#d9afe7"/><text x="198" y="158" fill="#0b2032" font-size="8" text-anchor="middle">h⁺</text>
    ${arrow(178,137,253,137,'#85cbe8')}${arrow(198,157,118,157,'#d9afe7')}
    ${txt(101,193,'정공 수집',8,'#d9afe7')}${txt(272,193,'전자 수집',8,'#85cbe8')}
    <path d="M104 174V196H397V126" fill="none" stroke="#7894a5" stroke-width="1.5"/>
    <path d="M275 174V196H345" fill="none" stroke="#7894a5" stroke-width="1.5"/>
    ${txt(104,210,'p측 단자 − (역바이어스)',8,'#d9afe7')}${txt(300,210,'n측 단자',8,'#85cbe8')}
    <path d="M456 78L456 194L566 136Z" fill="#142f43" stroke="#19b5a5" stroke-width="2"/>
    ${txt(475,126,'−',12,'#d9afe7')}${txt(475,163,'+',12,'#71e0cc')}
    <path d="M397 126H456M456 163H430V190" fill="none" stroke="#7894a5" stroke-width="1.5"/>
    <path d="M566 136H632V91H432V126" fill="none" stroke="#d28be7" stroke-width="1.7"/>
    <rect x="493" y="83" width="52" height="16" fill="#10283b" stroke="#d28be7"/><text x="519" y="95" fill="#ead9ef" font-size="9" text-anchor="middle">Rf</text>
    <path d="M430 190H416M423 195H416M420 200H416" stroke="#8baab9" stroke-width="1.3"/>
    ${txt(632,129,'Vout',9,'#d9afe7','start')}${txt(425,116,'광전류',8,'#71e0cc','end')}
    ${txt(370,239,'빛이 많을수록 생성되는 전하와 광전류가 커집니다.',9,'#8eaab9')}`),
  'm5-l1': lesson => frame(lesson, `
    ${txt(370,30,'MOS 커패시터 적층과 표면 전하',13,'#71e0cc')}
    <rect x="197" y="62" width="346" height="34" fill="#6f8192" stroke="#a9c4d0"/>${txt(370,84,'금속 게이트 (+)',11,'#f0f5f6')}
    <rect x="197" y="96" width="346" height="20" fill="#75547e" stroke="#b891c2"/>${txt(370,110,'게이트 절연막 (산화막)',9,'#f3e9f5')}
    <rect x="197" y="116" width="346" height="88" fill="#1d536c" stroke="#477d94"/>
    ${[240,300,360,420,480].map(x=>`<circle cx="${x}" cy="128" r="8" fill="#85cbe8"/><text x="${x}" y="132" fill="#0b2032" font-size="10" text-anchor="middle">−</text>`).join('')}
    ${txt(370,152,'표면 반전층: 전자(−) 모임',9,'#a8e6f5')}
    ${txt(370,186,'p형 반도체 기판',10,'#dcecef')}
    ${txt(370,232,'게이트 양전압이 표면에 음전하를 끌어모은다',9,'#8eaab9')}`),

  'm5-l4': lesson => frame(lesson, `
    ${txt(370,28,'n채널 MOSFET 단면과 채널 형성',13,'#71e0cc')}
    <rect x="150" y="140" width="440" height="72" fill="#1b4963" stroke="#3e6c82"/>${txt(370,196,'p형 바디 / 기판',10,'#b8ced8')}
    <rect x="190" y="112" width="80" height="28" fill="#35728a"/>${txt(230,130,'Source n⁺',8,'#eff7f6')}
    <rect x="470" y="112" width="80" height="28" fill="#35728a"/>${txt(510,130,'Drain n⁺',8,'#eff7f6')}
    <rect x="270" y="104" width="200" height="8" fill="#75547e" stroke="#b891c2"/>${txt(370,100,'산화막',8,'#d9b8e4')}
    <rect x="270" y="72" width="200" height="28" fill="#6f8192" stroke="#a9c4d0"/>${txt(370,90,'Gate 전극 (+)',10,'#f0f5f6')}
    <path d="M273 121H467" stroke="#71e0cc" stroke-width="6"/>${txt(370,136,'반전 채널 (전자)',9,'#e4f7f4')}
    ${arrow(300,158,440,158,'#19b5a5',2.5)}${txt(370,176,'전자 이동: 소스 → 드레인',9,'#71e0cc')}
    ${txt(230,62,'V_S = 0 (기준)',8,'#9bb7c5')}${txt(510,62,'V_DS > 0 (+)',8,'#f1c56b')}
    ${txt(370,238,'게이트가 채널 전하를 만들고 드레인 전계가 전자를 움직인다',9,'#8eaab9')}`)

};

export const specialDiagrams = diagrams;
export { txt, arrow, frame };
