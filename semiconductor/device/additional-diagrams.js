import { frame, txt, arrow } from './special-diagrams.js';

export const additionalDiagrams = {
  'm5-l2': lesson => frame(lesson, `
    ${txt(150,30,'축적 (V_G < 0)',12,'#d9afe7')}${txt(370,30,'공핍 (약한 V_G > 0)',12,'#c9dce3')}${txt(590,30,'반전 (강한 V_G > 0)',12,'#71e0cc')}
    ${[53,275,497].map(x=>`<rect x="${x}" y="44" width="190" height="168" fill="#10283b" stroke="#31536b"/>`).join('')}
    ${[53,275,497].map((x,i)=>`
      <path d="M${x+16} 108C${x+76} 108 ${x+102} ${i===0?83:i===2?136:105} ${x+174} ${i===0?83:i===2?136:105}" fill="none" stroke="#85cbe8" stroke-width="2.5"/>
      <path d="M${x+16} 157C${x+76} 157 ${x+102} ${i===0?132:i===2?185:154} ${x+174} ${i===0?132:i===2?185:154}" fill="none" stroke="#71e0cc" stroke-width="2.5"/>
      <path d="M${x+16} 132H${x+174}" stroke="#f1c56b" stroke-width="1.8" stroke-dasharray="5 3"/>
      ${txt(x+28,100,'EC',8,'#85cbe8','start')}${txt(x+28,126,'EF',8,'#f1c56b','start')}${txt(x+28,152,'EV',8,'#71e0cc','start')}
      ${i===0?[150,168,186].map(dx=>`<circle cx="${x+dx}" cy="140" r="7" fill="#d9afe7"/><text x="${x+dx}" y="144" fill="#0b2032" font-size="9" text-anchor="middle">+</text>`).join(''):''}
      ${i===2?[150,168,186].map(dx=>`<circle cx="${x+dx}" cy="128" r="7" fill="#85cbe8"/><text x="${x+dx}" y="132" fill="#0b2032" font-size="10" text-anchor="middle">−</text>`).join(''):''}
      ${txt(x+95,199,i===0?'정공(+)이 표면에 모임':i===1?'표면 전하가 줄어듦':'전자(−) 채널 생성',8,i===2?'#71e0cc':'#d9afe7')}`).join('')}
    ${arrow(120,228,620,228,'#7894a5',1.8)}${txt(370,246,'벌크 → 표면 (게이트 아래) 방향',9,'#8eaab9')}`),

  'm5-l3': lesson => frame(lesson, `
    ${txt(370,30,'게이트 전압에 따른 표면 전하',12,'#71e0cc')}
    <path d="M85 60V203H655" fill="none" stroke="#7894a5" stroke-width="1.5"/>
    ${txt(98,72,'전하 크기',9,'#9bb7c5','start')}${txt(652,221,'게이트 전압 V_G →',9,'#9bb7c5','end')}
    <path d="M100 96C170 100 225 112 285 140S355 172 400 176H635" fill="none" stroke="#d28be7" stroke-width="2.5"/>
    <path d="M250 188C320 186 375 168 420 150S500 138 635 138" fill="none" stroke="#f1c56b" stroke-width="2.5"/>
    <path d="M100 190H400C420 190 432 188 446 182S492 132 545 104S605 80 635 74" fill="none" stroke="#19b5a5" stroke-width="3"/>
    <path d="M300 58V204" stroke="#8eaab9" stroke-dasharray="3 4"/>${txt(300,52,'평탄대 V_FB',8,'#8eaab9')}
    <path d="M446 58V204" stroke="#f1c56b" stroke-dasharray="4 4"/><circle cx="446" cy="182" r="5" fill="#f1c56b"/>
    ${txt(446,52,'문턱 V_T',9,'#f1c56b')}
    ${txt(170,86,'축적 정공 전하',9,'#d9afe7')}${txt(560,128,'공핍 전하 (포화)',9,'#f1c56b')}${txt(560,92,'반전 전자 전하',9,'#71e0cc')}
    ${txt(400,170,'약한 반전',8,'#71e0cc')}
    ${txt(370,241,'문턱 이후 반전 전하가 빠르게 늘어나 채널이 된다',9,'#8eaab9')}`),

  'm5-l5': lesson => frame(lesson, `
    ${txt(190,30,'출력: V_DS에 따른 I_D',11,'#71e0cc')}${txt(552,30,'전달: V_GS에 따른 I_D (V_DS 고정)',11,'#d9afe7')}
    <path d="M60 58V198H351M399 58V198H682" fill="none" stroke="#536f82"/>
    <path d="M77 190C108 158 145 132 333 130M77 190C109 138 150 100 333 96M77 190C112 116 156 76 333 70" fill="none" stroke="#19b5a5" stroke-width="2.5"/>
    <path d="M150 58C185 95 235 140 333 178" fill="none" stroke="#f1c56b" stroke-width="1.6" stroke-dasharray="4 4"/>
    ${txt(215,82,'핀치오프 경계',8,'#f1c56b')}
    ${txt(105,150,'선형 영역',8,'#71e0cc')}${txt(290,118,'포화 영역',8,'#71e0cc')}
    ${txt(190,214,'드레인 전압 V_DS →',8,'#9bb7c5')}${txt(66,70,'I_D',8,'#9bb7c5','start')}
    ${txt(250,64,'V_GS 높을수록 전류 큼',8,'#71e0cc')}
    <path d="M421 192H520C545 192 556 188 568 176S600 120 625 92S655 72 672 70" fill="none" stroke="#d28be7" stroke-width="3"/>
    <path d="M545 58V198" stroke="#f1c56b" stroke-dasharray="4 4"/>${txt(545,52,'V_T',8,'#f1c56b')}
    ${txt(478,182,'약한 전류',8,'#d9afe7')}
    ${txt(552,214,'게이트 전압 V_GS →',8,'#9bb7c5')}${txt(405,70,'I_D',8,'#9bb7c5','start')}
    ${txt(370,240,'출력 곡선의 영역과 전달 곡선의 문턱을 비교한다',9,'#8eaab9')}`),

  'm6-l1': lesson => frame(lesson, `
    ${txt(180,34,'바디 역바이어스가 공핍층을 넓힘',10,'#71e0cc')}${txt(548,34,'문턱전압 상승',11,'#d9afe7')}
    <rect x="48" y="55" width="270" height="148" fill="#10283b" stroke="#31536b"/>
    <rect x="126" y="62" width="112" height="16" fill="#d28be7"/>${txt(182,74,'게이트',8,'#f3e7f5')}
    <rect x="126" y="78" width="112" height="7" fill="#f1c56b"/>${txt(244,85,'산화막',7,'#f1c56b','start')}
    <rect x="126" y="85" width="112" height="7" fill="#19b5a5"/>${txt(244,92,'채널',7,'#71e0cc','start')}
    <rect x="75" y="92" width="75" height="27" fill="#35728a"/>${txt(112,110,'소스 n⁺',8,'#eef7f7')}
    <rect x="219" y="92" width="75" height="27" fill="#35728a"/>${txt(256,110,'드레인 n⁺',8,'#eef7f7')}
    <rect x="75" y="119" width="219" height="68" fill="#1b4963"/>${txt(183,178,'p형 바디',9,'#d5e6ec')}
    <path d="M151 121Q183 99 219 121M151 128Q183 109 219 128" fill="none" stroke="#f1c56b" stroke-dasharray="4 3"/>
    ${txt(182,198,'VSB 증가 → 공핍층 확대',8,'#f1c56b')}
    <path d="M397 58V202H680" fill="none" stroke="#536f82"/>
    <path d="M424 184C460 150 510 118 570 102S640 88 662 84" fill="none" stroke="#d28be7" stroke-width="3"/>
    <circle cx="424" cy="184" r="4" fill="#f1c56b"/>${txt(424,199,'V_T0 (V_SB=0)',7,'#f1c56b')}
    ${txt(408,70,'Vt',8,'#d9afe7','start')}${txt(659,220,'바디 전압 VSB →',8,'#9bb7c5','end')}`),

  'm6-l2': lesson => frame(lesson, `
    ${txt(184,34,'CMOS 인버터 회로',12,'#71e0cc')}${txt(552,34,'입력과 반대인 출력',12,'#d9afe7')}
    <path d="M200 60V82M200 168V197M200 197V211" stroke="#7894a5" fill="none" stroke-width="1.5"/>
    <path d="M120 126H150M150 100V152M150 100H172M150 152H172" stroke="#f1c56b" fill="none" stroke-width="1.5"/>
    <path d="M172 84H222V122H172ZM172 130H222V166H172Z" fill="#153a52" stroke="#19b5a5"/>
    <path d="M222 126H282" stroke="#71e0cc" fill="none" stroke-width="1.5"/><circle cx="222" cy="126" r="3" fill="#71e0cc"/>
    ${txt(197,108,'PMOS',8,'#dcecf0')}${txt(197,153,'NMOS',8,'#dcecf0')}${txt(200,56,'VDD',8,'#71e0cc')}${txt(112,121,'IN',8,'#f1c56b','end')}${txt(150,92,'공통 게이트',7,'#f1c56b')}${txt(290,130,'OUT',8,'#71e0cc','start')}${txt(200,225,'GND',8,'#9bb7c5')}
    <path d="M399 60V204H686M399 128H686" stroke="#536f82" fill="none"/>
    <path d="M421 66C477 67 498 70 519 82S542 123 556 147S589 190 660 195" fill="none" stroke="#d28be7" stroke-width="3"/>
    ${txt(413,75,'Vout',8,'#d9afe7','start')}${txt(678,221,'Vin →',8,'#9bb7c5','end')}${txt(556,119,'전환',8,'#f1c56b')}
    ${txt(370,242,'입력이 높으면 NMOS가 출력을 낮춘다',9,'#8eaab9')}`),

  'm6-l3': lesson => frame(lesson, `
    ${txt(370,34,'문턱 아래에도 작은 전류가 흐른다',12,'#71e0cc')}
    <path d="M100 61V205H658" stroke="#7894a5" fill="none" stroke-width="1.5"/>
    ${txt(109,72,'로그 전류',9,'#9bb7c5','start')}${txt(650,221,'게이트 전압 Vg →',9,'#9bb7c5','end')}
    <path d="M123 164H647M123 123H647M123 82H647" stroke="#244257" stroke-dasharray="2 5"/>
    ${txt(96,167,'10⁻⁹',7,'#7894a5','end')}${txt(96,126,'10⁻⁸',7,'#7894a5','end')}${txt(96,85,'10⁻⁷',7,'#7894a5','end')}${txt(96,204,'10⁻¹⁰',7,'#7894a5','end')}
    <path d="M123 186L485 65C545 58 600 52 647 44" fill="none" stroke="#19b5a5" stroke-width="3"/>
    <path d="M492 58V204" stroke="#f1c56b" stroke-dasharray="4 4"/>
    <path d="M282 164H323M282 158V170M323 158V170" stroke="#f1c56b" stroke-width="1.5"/>
    ${txt(302,152,'S: 전류 10배 구간',8,'#f1c56b')}
    ${txt(492,52,'Vt',9,'#f1c56b')}${txt(360,114,'약한 반전 · 작은 전류',9,'#71e0cc')}${txt(579,81,'강한 반전',9,'#d9afe7')}
    ${txt(370,242,'로그 축에서는 약한 전류도 보인다',9,'#8eaab9')}`),

  'm6-l4': lesson => frame(lesson, `
    ${txt(370,34,'드레인 전계가 소스 장벽을 낮춤 (DIBL)',11,'#71e0cc')}
    <path d="M90 197H654M90 62V197" stroke="#7894a5" fill="none"/>
    ${txt(96,75,'에너지 E_C',8,'#9bb7c5','start')}${txt(650,215,'소스 → 채널 → 드레인',8,'#9bb7c5','end')}
    <rect x="213" y="52" width="219" height="12" fill="#d28be7"/>${txt(322,61,'게이트',7,'#f3e7f5')}
    <path d="M213 197V70M432 197V70" stroke="#31536b" stroke-dasharray="3 4"/>
    ${txt(322,210,'채널 구간',8,'#8eaab9')}
    <path d="M110 166H213C249 166 253 91 308 91S365 166 432 166H637" fill="none" stroke="#85cbe8" stroke-width="3"/>
    <path d="M110 166H213C249 166 253 121 308 121S380 150 432 152C500 154 580 158 637 160" fill="none" stroke="#f1c56b" stroke-width="3"/>
    <rect x="115" y="115" width="83" height="42" fill="#24516a" opacity="0.55"/>${txt(156,141,'소스',8,'#e0eef2')}
    <rect x="455" y="115" width="171" height="42" fill="#24516a" opacity="0.55"/>${txt(540,141,'드레인',8,'#e0eef2')}
    ${txt(308,81,'작은 Vd · 장벽 높음',8,'#85cbe8')}${txt(308,113,'큰 Vd · 장벽 낮음',8,'#f1c56b')}
    ${txt(560,150,'드레인 쪽 하강',7,'#f1c56b')}
    ${txt(370,242,'드레인이 게이트의 제어를 약하게 한다',9,'#8eaab9')}`),

  'm6-l5': lesson => frame(lesson, `
    ${txt(180,34,'부하 커패시터를 충전·방전',11,'#71e0cc')}${txt(552,34,'스위칭이 잦으면 전력 증가',10,'#d9afe7')}
    <path d="M155 59V81M155 170V197M155 197V211M100 126H132M155 126H246M246 126V161M246 168V198M232 198H260M238 204H254" fill="none" stroke="#7894a5" stroke-width="1.5"/>
    <rect x="132" y="82" width="46" height="36" fill="#153a52" stroke="#19b5a5"/>${txt(155,105,'PMOS',8,'#dcecf0')}
    <rect x="132" y="132" width="46" height="36" fill="#153a52" stroke="#19b5a5"/>${txt(155,155,'NMOS',8,'#dcecf0')}
    <path d="M239 161H253M239 168H253" stroke="#f1c56b" stroke-width="2"/>${txt(265,169,'C부하',8,'#f1c56b','start')}${txt(155,55,'VDD',8,'#71e0cc')}${txt(246,118,'출력',8,'#71e0cc')}${txt(92,121,'IN',8,'#f1c56b','end')}${txt(155,225,'GND',8,'#9bb7c5')}
    <path d="M389 61V200H679M389 130H679" stroke="#536f82" fill="none"/>
    <path d="M410 82H466V168H521V82H578V168H650" fill="none" stroke="#19b5a5" stroke-width="2.5"/>
    <path d="M410 177H482C492 177 496 168 498 150S500 92 504 82L512 76H537V177H594C604 177 608 168 610 150S612 92 616 82L624 76H650" fill="none" stroke="#d28be7" stroke-width="2.5"/>
    <path d="M466 60V200M498 60V200" stroke="#f1c56b" stroke-dasharray="3 4"/>${txt(482,54,'지연',8,'#f1c56b')}
    ${txt(405,72,'Vin',8,'#19b5a5','start')}${txt(405,192,'Vout',8,'#d9afe7','start')}${txt(660,220,'시간 →',8,'#9bb7c5','end')}
    ${txt(370,241,'충전과 방전이 반복될수록 에너지를 쓴다',9,'#8eaab9')}`),




  'm7-l1': lesson => frame(lesson, `
    ${txt(225,34,'NPN 단면과 전자 흐름 (활성 모드)',11,'#71e0cc')}${txt(590,34,'동작 영역',11,'#d9afe7')}
    <path d="M105 88V64M225 88V64M345 88V64" stroke="#7894a5" stroke-width="1.5"/>
    ${txt(105,56,'E 이미터',9,'#71e0cc')}${txt(225,56,'B 베이스',9,'#f1c56b')}${txt(345,56,'C 컬렉터',9,'#71e0cc')}
    <rect x="45" y="88" width="120" height="96" fill="#2a5870" stroke="#4b7c92"/>${txt(105,128,'이미터 n⁺',10,'#e1edf0')}${txt(105,148,'강한 도핑',8,'#9fb9c5')}
    <rect x="165" y="88" width="120" height="96" fill="#765276" stroke="#ba8bb8"/>${txt(225,128,'얇은 베이스 p',10,'#f3e9f3')}${txt(225,148,'약한 도핑',8,'#d9c3d9')}
    <rect x="285" y="88" width="120" height="96" fill="#1d536c" stroke="#477d94"/>${txt(345,128,'컬렉터 n',10,'#e1edf0')}${txt(345,148,'전하 수집',8,'#9fb9c5')}
    ${arrow(70,168,200,168,'#19b5a5',2.5)}${arrow(255,168,385,168,'#19b5a5',2.5)}
    ${txt(165,202,'EB 접합: 순바이어스',8,'#f1c56b')}${txt(285,202,'CB 접합: 역바이어스',8,'#85cbe8')}
    <rect x="445" y="58" width="270" height="132" fill="#10283b" stroke="#31536b"/>
    <path d="M445 91H715M445 124H715M445 157H715M560 58V190" stroke="#31536b"/>
    ${txt(502,80,'영역',8,'#9bb7c5')}${txt(637,80,'EB / CB 접합',8,'#9bb7c5')}
    ${txt(502,113,'차단',9,'#c8d6dd')}${txt(637,113,'역 / 역',8,'#c8d6dd')}
    ${txt(502,146,'활성',9,'#71e0cc')}${txt(637,146,'순 / 역',8,'#71e0cc')}
    ${txt(502,179,'포화',9,'#f1c56b')}${txt(637,179,'순 / 순',8,'#f1c56b')}
    ${txt(370,242,'전자 주입 → 얇은 베이스 수송 → 컬렉터 수집',9,'#8eaab9')}`),

  'm7-l2': lesson => frame(lesson, `
    ${txt(205,34,'V_BE가 커지면 I_C 급증',11,'#71e0cc')}${txt(560,34,'에버스-몰 두 접합 모델',11,'#d9afe7')}
    <path d="M70 60V203H370" stroke="#7894a5" fill="none"/>
    ${txt(76,72,'컬렉터 전류 I_C',9,'#9bb7c5','start')}${txt(366,221,'V_BE →',9,'#9bb7c5','end')}
    <path d="M86 194C170 194 230 190 270 172S330 110 348 62" fill="none" stroke="#19b5a5" stroke-width="3"/>
    <circle cx="300" cy="140" r="5" fill="#f1c56b"/>${txt(292,128,'작은 ΔV_BE → 큰 ΔI_C',8,'#f1c56b')}
    <path d="M410 120H470M470 92V148M470 92H540M470 148H540M540 92V148M540 120H620M620 92V148M620 92H690M620 148H690" fill="none" stroke="#7894a5" stroke-width="1.5"/>
    <path d="M492 108L508 120L492 132Z" fill="#19b5a5"/><path d="M510 104V136" stroke="#f1c56b" stroke-width="2"/>
    <path d="M642 108L658 120L642 132Z" fill="#d28be7"/><path d="M660 104V136" stroke="#f1c56b" stroke-width="2"/>
    <circle cx="580" cy="120" r="16" fill="#153a52" stroke="#f1c56b"/>${arrow(580,132,580,108,'#f1c56b',2)}
    ${txt(400,124,'B',9,'#f1c56b','end')}${txt(505,84,'EB 접합',8,'#71e0cc')}${txt(650,84,'CB 접합',8,'#d9afe7')}
    ${txt(505,166,'E',9,'#71e0cc')}${txt(650,166,'C',9,'#71e0cc')}
    ${txt(580,166,'α_F·I_E',8,'#f1c56b')}${txt(580,196,'종속 전류원',8,'#9bb7c5')}
    ${txt(370,242,'BJT의 전류 변화는 접합 주입에서 시작한다',9,'#8eaab9')}`),

  'm7-l3': lesson => frame(lesson, `
    ${txt(182,34,'공통 이미터 회로',11,'#71e0cc')}${txt(552,34,'부하선과 동작점 Q',11,'#d9afe7')}
    ${txt(210,52,'V_CC',9,'#71e0cc')}<path d="M210 58V74" stroke="#7894a5" stroke-width="1.5"/>
    <path d="M196 74L210 82L224 74L196 90L224 98L196 106L210 114" fill="none" stroke="#f1c56b" stroke-width="1.5"/>
    ${txt(232,98,'R_C',8,'#f1c56b','start')}
    <path d="M210 114V132M120 150H168M168 132V168M210 132L176 146M210 168L176 154M168 150H176" fill="none" stroke="#7894a5" stroke-width="1.5"/>
    <path d="M196 160L210 168L196 176Z" fill="#19b5a5"/>
    ${txt(112,146,'입력',8,'#f1c56b','end')}${txt(150,140,'B',8,'#f1c56b')}${txt(222,136,'C',8,'#71e0cc','start')}
    <path d="M210 132H292" stroke="#71e0cc" stroke-width="1.5"/><circle cx="210" cy="132" r="3" fill="#71e0cc"/>${txt(298,136,'출력',8,'#71e0cc','start')}
    <path d="M210 176V196M196 196H224M201 202H219M206 208H214" stroke="#7894a5" stroke-width="1.5"/>
    ${txt(238,200,'이미터 공통 (접지)',8,'#9bb7c5','start')}
    <path d="M397 58V199H682" stroke="#7894a5" fill="none"/>
    <path d="M414 188C440 188 458 178 470 162S520 148 672 142M414 162C445 162 465 148 480 128S540 108 672 102M414 134C450 134 472 116 490 92S555 70 672 66" fill="none" stroke="#85cbe8" stroke-width="2"/>
    ${txt(640,136,'I_B 작음',7,'#85cbe8')}${txt(640,96,'I_B 중간',7,'#85cbe8')}${txt(640,60,'I_B 큼',7,'#85cbe8')}
    <path d="M424 70L644 190" stroke="#f1c56b" stroke-width="2"/>
    <circle cx="534" cy="130" r="5" fill="#f1c56b"/>${txt(546,124,'Q',10,'#f1c56b','start')}
    ${txt(675,216,'V_CE →',8,'#9bb7c5','end')}${txt(404,68,'I_C',8,'#9bb7c5','start')}
    ${txt(370,242,'Q점이 안전한 증폭 범위를 정한다',9,'#8eaab9')}`),

  'm7-l4': lesson => frame(lesson, `
    ${txt(370,34,'분압 바이어스와 이미터 음귀환',12,'#71e0cc')}
    <path d="M120 52H560" stroke="#7894a5" stroke-width="1.5"/>${txt(340,44,'V_CC',9,'#71e0cc')}
    <path d="M180 52V68M180 118V142M180 168V196" stroke="#7894a5" stroke-width="1.5"/>
    <path d="M166 68L180 76L194 68L166 84L194 92L166 100L180 108" fill="none" stroke="#d28be7" stroke-width="1.5"/>
    <path d="M166 142L180 150L194 142L166 158L194 166L166 174L180 182" fill="none" stroke="#d28be7" stroke-width="1.5"/>
    <path d="M180 108V142M180 182V196" stroke="#7894a5" stroke-width="1.5"/>
    ${txt(152,92,'R1',9,'#d9afe7','end')}${txt(152,166,'R2',9,'#d9afe7','end')}
    <path d="M180 125H300" stroke="#f1c56b" stroke-width="1.5"/><circle cx="180" cy="125" r="3" fill="#f1c56b"/>
    <path d="M420 52V68M420 118V132" stroke="#7894a5" stroke-width="1.5"/>
    <path d="M406 68L420 76L434 68L406 84L434 92L406 100L420 108" fill="none" stroke="#f1c56b" stroke-width="1.5"/>
    <path d="M420 108V132" stroke="#7894a5" stroke-width="1.5"/>${txt(442,92,'R_C',9,'#f1c56b','start')}
    <path d="M300 107V143M300 125H312M420 132L316 116M420 168L316 134" fill="none" stroke="#7894a5" stroke-width="1.5"/>
    <path d="M404 158L420 168L404 178Z" fill="#19b5a5"/>
    ${txt(345,100,'Q1',9,'#dcecf0')}${txt(288,118,'B',8,'#f1c56b','end')}${txt(432,136,'C',8,'#71e0cc','start')}
    <path d="M420 132H520" stroke="#71e0cc" stroke-width="1.5"/><circle cx="420" cy="132" r="3" fill="#71e0cc"/>${txt(528,136,'출력',8,'#71e0cc','start')}
    <path d="M420 168V182" stroke="#7894a5" stroke-width="1.5"/>
    <path d="M406 182L420 190L434 182L406 196L434 204L420 212" fill="none" stroke="#19b5a5" stroke-width="1.5"/>
    ${txt(442,200,'R_E',9,'#71e0cc','start')}
    <path d="M120 222H560M180 196V222M420 212V222" stroke="#7894a5" stroke-width="1.5"/>
    ${txt(340,238,'GND',9,'#9bb7c5')}
    <path d="M470 196C420 232 300 232 250 150" fill="none" stroke="#f1c56b" stroke-width="1.8" marker-end="url(#sd-gold)"/>
    ${txt(585,182,'전류↑ → R_E 전압↑',8,'#f1c56b')}${txt(585,198,'→ V_BE↓ → 안정',8,'#f1c56b')}
    ${txt(180,250,'온도에 따른 전류 변화를 되돌린다',9,'#8eaab9')}`),

  'm7-l5': lesson => frame(lesson, `
    ${txt(370,34,'하이브리드-π 등가회로',12,'#71e0cc')}
    <path d="M120 90H250M120 190H640M250 90V190M430 90V190M560 90V190M640 90V190" fill="none" stroke="#7894a5" stroke-width="1.5"/>
    ${txt(112,94,'B',10,'#f1c56b','end')}${txt(112,194,'E',10,'#9bb7c5','end')}${txt(648,94,'C',10,'#71e0cc','start')}
    <path d="M236 112L250 120L264 112L236 128L264 136L236 152L264 160L250 168" fill="none" stroke="#19b5a5" stroke-width="1.5"/>
    <path d="M250 90V112M250 168V190" stroke="#7894a5" stroke-width="1.5"/>
    ${txt(222,144,'r_π',10,'#71e0cc','end')}${txt(278,144,'v_π',10,'#f1c56b','start')}
    ${txt(278,124,'+',10,'#f1c56b','start')}${txt(278,166,'−',10,'#f1c56b','start')}
    <circle cx="430" cy="140" r="24" fill="#153a52" stroke="#f1c56b"/>
    ${arrow(430,158,430,122,'#f1c56b',2.5)}
    <path d="M430 90V116M430 164V190" stroke="#7894a5" stroke-width="1.5"/>
    ${txt(430,108,'g_m v_π',9,'#f1c56b')}${txt(430,182,'종속 전류원',8,'#9bb7c5')}
    <path d="M546 112L560 120L574 112L546 128L574 136L546 152L574 160L560 168" fill="none" stroke="#d28be7" stroke-width="1.5"/>
    <path d="M560 90V112M560 168V190" stroke="#7894a5" stroke-width="1.5"/>
    ${txt(588,144,'r_o',10,'#d9afe7','start')}
    <path d="M330 90V128M314 128H346M314 136H346M330 136V190" stroke="#85cbe8" stroke-width="1.5" fill="none"/>
    ${txt(330,116,'C_π',9,'#85cbe8')}
    <path d="M250 62H560M385 62V54M393 62V54" stroke="#85cbe8" stroke-width="1.5" fill="none"/>
    <path d="M250 62V90M560 62V90" stroke="#7894a5" stroke-width="1.5"/>
    ${txt(389,46,'C_μ (밀러 효과)',9,'#85cbe8')}
    ${txt(370,232,'동작점을 선형화한 소신호 모델 · C_π·C_μ가 고주파 응답을 정한다',9,'#8eaab9')}`),

  'm8-l1': lesson => frame(lesson, `
    ${txt(370,30,'JFET: 공핍층이 n채널을 좁힌다',12,'#71e0cc')}
    <rect x="180" y="105" width="380" height="62" fill="#245b73" stroke="#4b879c"/>
    <rect x="300" y="72" width="140" height="33" fill="#664a72" stroke="#bc88c7"/>
    <rect x="300" y="167" width="140" height="33" fill="#664a72" stroke="#bc88c7"/>
    ${txt(370,93,'p⁺ 게이트',10,'#f1ddf4')}${txt(370,188,'p⁺ 게이트',10,'#f1ddf4')}
    <path d="M300 105H440L408 128H332Z" fill="#d28be7" opacity=".45"/>
    <path d="M300 167H440L408 144H332Z" fill="#d28be7" opacity=".45"/>
    ${txt(370,139,'좁아진 채널',9,'#e5fbf6')}
    ${txt(486,120,'공핍층',9,'#d9afe7','start')}
    <path d="M440 116H482" stroke="#d28be7" stroke-dasharray="3 3"/>
    <rect x="150" y="118" width="30" height="36" fill="#f1c56b"/><rect x="560" y="118" width="30" height="36" fill="#f1c56b"/>
    ${txt(165,102,'소스 S',10,'#f1c56b')}${txt(575,102,'드레인 D (+)',10,'#f1c56b')}
    ${arrow(196,136,544,136,'#f1c56b',2.5)}
    ${txt(370,60,'게이트 전압 V_GS < 0 (역바이어스)',10,'#d9afe7')}
    ${txt(370,232,'게이트를 더 음으로 걸수록 공핍층이 넓어져 전류가 줄어든다',9,'#8eaab9')}`),

  'm8-l2': lesson => frame(lesson, `
    ${txt(370,30,'FinFET 횡단면: 게이트가 핀 세 면을 감싼다',12,'#71e0cc')}
    <rect x="200" y="190" width="340" height="30" fill="#173b55" stroke="#42677d"/>
    ${txt(370,210,'실리콘 바디 (기판)',10,'#c4d8df')}
    <rect x="344" y="92" width="52" height="98" fill="#2b7183" stroke="#7de0d0"/>
    ${txt(370,146,'핀',11,'#eff8f7')}${txt(370,162,'채널',9,'#eff8f7')}
    <path d="M318 190V106Q318 78 346 78H394Q422 78 422 106V190" fill="none" stroke="#d28be7" stroke-width="13"/>
    ${txt(370,62,'3면 게이트',11,'#d9a8ea')}
    <path d="M344 68H396M344 63V73M396 63V73" stroke="#f1c56b" stroke-width="1.5"/>
    ${txt(452,72,'W_fin',9,'#f1c56b','start')}
    <path d="M448 92V190M443 92H453M443 190H453" stroke="#f1c56b" stroke-width="1.5"/>
    ${txt(462,146,'H_fin',9,'#f1c56b','start')}
    ${txt(370,242,'전류 방향은 지면 수직 (소스·드레인은 단면 앞뒤) · 유효 폭 W_eff≈2H_fin+W_fin',9,'#8eaab9')}`),

  'm8-l3': lesson => frame(lesson, `
    ${txt(370,30,'GAA: 게이트가 나노시트 전체를 둘러싼다',12,'#71e0cc')}
    <rect x="264" y="66" width="212" height="140" rx="20" fill="#392c50" stroke="#d28be7" stroke-width="4"/>
    ${[92,132,172].map((y,i)=>`<rect x="296" y="${y}" width="148" height="18" rx="8" fill="#26768a" stroke="#71e0cc"/>${txt(370,y+13,'나노시트 '+(i+1),8,'#e5f3f3')}`).join('')}
    <path d="M476 100L540 84" stroke="#d9a8ea" stroke-dasharray="3 3"/>
    ${txt(546,88,'게이트 (모든 면)',10,'#d9a8ea','start')}
    ${txt(370,232,'적층 시트마다 채널이 형성된다 · 전류 방향은 지면 수직 (소스·드레인은 단면 앞뒤)',9,'#8eaab9')}`),


  'm8-l4': lesson => frame(lesson, `
    ${txt(195,30,'적층 단면',12,'#71e0cc')}${txt(545,30,'깊이 방향 밴드도',12,'#71e0cc')}
    <rect x="90" y="58" width="52" height="16" fill="#f1c56b"/><rect x="169" y="58" width="52" height="16" fill="#d28be7"/><rect x="248" y="58" width="52" height="16" fill="#f1c56b"/>
    ${txt(116,50,'소스',9,'#f1c56b')}${txt(195,50,'게이트',9,'#d9a8ea')}${txt(274,50,'드레인',9,'#f1c56b')}
    <rect x="80" y="74" width="230" height="42" fill="#392c50" stroke="#865d91"/>
    ${txt(195,100,'AlGaN 장벽층',10,'#eadcf0')}
    <path d="M80 122H310" stroke="#f1c56b" stroke-width="3" stroke-dasharray="6 3"/>
    ${txt(195,140,'2DEG (계면 전자층)',9,'#f1c56b')}
    <rect x="80" y="148" width="230" height="58" fill="#153b54" stroke="#3a748a"/>
    ${txt(195,182,'GaN 채널·버퍼',10,'#dff3f5')}
    <path d="M400 60V206M400 206H690" stroke="#7894a5" fill="none"/>
    ${txt(688,222,'깊이 →',8,'#9bb7c5','end')}${txt(392,72,'에너지',8,'#9bb7c5','end')}
    <path d="M408 84H520L548 128L576 116H682" fill="none" stroke="#85cbe8" stroke-width="2.5"/>
    <path d="M408 150H520L548 196H682" fill="none" stroke="#71e0cc" stroke-width="2.5"/>
    <path d="M408 122H682" stroke="#f1c56b" stroke-width="1.8" stroke-dasharray="5 3"/>
    ${txt(420,78,'E_C',9,'#85cbe8','start')}${txt(420,144,'E_V',9,'#71e0cc','start')}${txt(420,116,'E_F',9,'#f1c56b','start')}
    ${txt(466,100,'AlGaN',9,'#d9afe7')}${txt(628,100,'GaN',9,'#71e0cc')}
    <circle cx="548" cy="122" r="4" fill="#f1c56b"/><circle cx="562" cy="120" r="4" fill="#f1c56b"/>
    ${txt(580,140,'삼각형 우물에 전자 모임',8,'#f1c56b','start')}
    ${txt(370,242,'계면에 얇은 전자 통로가 생긴다 · 가전자대도 밴드갭 차이만큼 아래에 있다',9,'#8eaab9')}`),

  'm8-l5': lesson => frame(lesson, `
    ${txt(370,28,'SOI: 절연층 위의 얇은 실리콘 소자층',12,'#71e0cc')}
    <rect x="330" y="52" width="80" height="34" fill="#664a72" stroke="#bc88c7"/>
    ${txt(370,73,'게이트',10,'#f1ddf4')}
    <rect x="145" y="92" width="450" height="40" fill="#24617a" stroke="#5ba9bb"/>
    <rect x="175" y="92" width="90" height="40" fill="#2b7183"/><rect x="475" y="92" width="90" height="40" fill="#2b7183"/>
    ${txt(220,117,'소스 n⁺',10,'#e3f2f4')}${txt(520,117,'드레인 n⁺',10,'#e3f2f4')}
    ${txt(370,117,'채널',9,'#e5fbf6')}
    <rect x="145" y="132" width="450" height="34" fill="#664a72" stroke="#bc88c7"/>
    ${txt(370,154,'매립 산화막 (BOX)',10,'#f1ddf4')}
    <rect x="145" y="166" width="450" height="44" fill="#173b55" stroke="#42677d"/>
    ${txt(370,193,'핸들 웨이퍼',11,'#c4d8df')}
    ${arrow(370,124,370,146,'#e07a5f',2.5)}
    <path d="M358 150L382 162M382 150L358 162" stroke="#e07a5f" stroke-width="2.5"/>
    ${txt(396,146,'열이 BOX에 막힘 (자기발열)',9,'#e8a08a','start')}
    ${txt(370,234,'기생 용량은 절연층 덕분에 작아진다',9,'#8eaab9')}`),

  'm9-l1': lesson => frame(lesson, `
    ${txt(370,30,'PIN 다이오드: 넓은 드리프트층이 역전압을 나눠 견딤',12,'#71e0cc')}
    ${txt(140,58,'−',14,'#f1c56b')}${txt(600,58,'+',14,'#f1c56b')}${txt(370,58,'역바이어스',9,'#f1c56b')}
    <rect x="76" y="66" width="128" height="62" fill="#315e78"/><rect x="204" y="66" width="332" height="62" fill="#76537d"/><rect x="536" y="66" width="128" height="62" fill="#1d536c"/>
    ${txt(140,94,'p⁺',15,'#e8f0f3')}${txt(140,114,'양극',9,'#a9c5d0')}
    ${txt(370,94,'n⁻ 드리프트층 (i층에 가까운 저도핑)',10,'#f2e8f3')}${txt(370,114,'공핍층이 층 전체로 넓어짐',9,'#d9c2de')}
    ${txt(600,94,'n⁺',15,'#e8f0f3')}${txt(600,114,'음극',9,'#a9c5d0')}
    ${arrow(500,97,240,97,'#f1c56b',2)}${txt(370,86,'전계 E',9,'#f1c56b')}
    <path d="M76 215V160H664" fill="none" stroke="#536f82"/>
    ${txt(84,152,'전계 크기',8,'#9bb7c5','start')}${txt(664,232,'위치 →',8,'#9bb7c5','end')}
    <path d="M204 215V172L536 196V215" fill="#d28be7" opacity=".25"/>
    <path d="M204 215V172L536 196V215" fill="none" stroke="#d28be7" stroke-width="2.5"/>
    ${txt(370,188,'전계가 넓게 퍼져 최대 전계가 낮아짐',9,'#e3c8ea')}
    ${txt(370,248,'순방향에서는 양쪽 주입으로 전도도 변조 · 저장 전하가 역회복을 만든다',9,'#8eaab9')}`),

  'm9-l2': lesson => frame(lesson, `
    ${txt(370,30,'수직형 파워 MOSFET: 표면 채널에서 아래 드레인으로',12,'#71e0cc')}
    <rect x="190" y="128" width="360" height="64" fill="#1d536c"/>
    ${txt(370,170,'n⁻ 드리프트층 · 역전압 지지',10,'#d5edf0')}
    <rect x="190" y="192" width="360" height="26" fill="#766046"/>
    ${txt(370,209,'n⁺ 기판 · 드레인',10,'#f2e7d4')}
    <rect x="228" y="92" width="112" height="48" rx="10" fill="#76537d"/>
    <rect x="400" y="92" width="112" height="48" rx="10" fill="#76537d"/>
    ${txt(284,132,'p바디',9,'#f2e8f3')}${txt(456,132,'p바디',9,'#f2e8f3')}
    <rect x="252" y="92" width="56" height="20" fill="#35728a"/><rect x="432" y="92" width="56" height="20" fill="#35728a"/>
    ${txt(280,106,'n⁺ 소스',8,'#eef7f7')}${txt(460,106,'n⁺ 소스',8,'#eef7f7')}
    <rect x="318" y="58" width="104" height="20" fill="#664a72" stroke="#bc88c7"/>
    ${txt(370,72,'게이트',10,'#f1ddf4')}
    <rect x="318" y="78" width="104" height="8" fill="#f1c56b"/>
    ${txt(436,86,'산화막',8,'#f1c56b','start')}
    <rect x="210" y="80" width="84" height="12" fill="#8a9ba5"/><rect x="446" y="80" width="84" height="12" fill="#8a9ba5"/>
    ${txt(252,72,'소스 금속',8,'#c8d6dd')}${txt(488,72,'소스 금속',8,'#c8d6dd')}
    ${arrow(312,102,352,102,'#f1c56b',2.5)}${arrow(428,102,388,102,'#f1c56b',2.5)}
    ${txt(370,116,'채널',8,'#f1c56b')}
    ${arrow(370,122,370,186,'#f1c56b',2.5)}
    ${txt(370,240,'p바디–드리프트 접합이 바디 다이오드 · 소스 금속이 바디를 단락시킨다',9,'#8eaab9')}`),

  'm9-l3': lesson => frame(lesson, `
    ${txt(370,30,'IGBT: MOS 채널 + 컬렉터 정공 주입',12,'#71e0cc')}
    <rect x="190" y="128" width="360" height="52" fill="#1d536c"/>
    ${txt(370,158,'n⁻ 드리프트층 · 전도도 변조',10,'#d5edf0')}
    <rect x="190" y="180" width="360" height="14" fill="#35728a"/>
    ${txt(370,191,'n 버퍼',8,'#e3f2f4')}
    <rect x="190" y="194" width="360" height="24" fill="#845341"/>
    ${txt(370,210,'p⁺ 컬렉터',10,'#f3ddd2')}
    <rect x="228" y="92" width="112" height="48" rx="10" fill="#76537d"/>
    <rect x="400" y="92" width="112" height="48" rx="10" fill="#76537d"/>
    ${txt(284,132,'p바디',9,'#f2e8f3')}${txt(456,132,'p바디',9,'#f2e8f3')}
    <rect x="252" y="92" width="56" height="20" fill="#35728a"/><rect x="432" y="92" width="56" height="20" fill="#35728a"/>
    ${txt(280,106,'n⁺ 에미터',8,'#eef7f7')}${txt(460,106,'n⁺ 에미터',8,'#eef7f7')}
    <rect x="318" y="58" width="104" height="20" fill="#664a72" stroke="#bc88c7"/>
    ${txt(370,72,'게이트',10,'#f1ddf4')}
    <rect x="318" y="78" width="104" height="8" fill="#f1c56b"/>
    <rect x="210" y="80" width="84" height="12" fill="#8a9ba5"/><rect x="446" y="80" width="84" height="12" fill="#8a9ba5"/>
    ${txt(252,72,'에미터 금속',8,'#c8d6dd')}${txt(488,72,'에미터 금속',8,'#c8d6dd')}
    ${arrow(312,102,350,102,'#85cbe8',2.5)}${arrow(428,102,390,102,'#85cbe8',2.5)}
    ${txt(370,116,'전자',8,'#85cbe8')}
    ${arrow(330,192,330,140,'#e07a5f',2.5)}${arrow(410,192,410,140,'#e07a5f',2.5)}
    ${txt(300,168,'정공 주입',8,'#e8a08a','end')}${txt(440,168,'정공 주입',8,'#e8a08a','start')}
    ${txt(370,240,'기생 사이리스터 래치업 방지: 에미터 금속이 p바디를 단락 · 턴오프 꼬리 전류 주의',9,'#8eaab9')}`),

  'm9-l4': lesson => frame(lesson, `
    ${txt(370,30,'와이드밴드갭 재료: 밴드갭 비교 (개념도)',12,'#71e0cc')}
    ${[150,370,590].map((x,i)=>`<rect x="${x-84}" y="44" width="168" height="168" fill="#10283b" stroke="#31536b"/>${txt(x,66,['실리콘','SiC','GaN'][i],12,i===0?'#c8d6dd':'#71e0cc')}
      <path d="M${x-52} ${i===0?118:84}H${x+52}" stroke="#85cbe8" stroke-width="3"/>
      <path d="M${x-52} 158H${x+52}" stroke="#d28be7" stroke-width="3"/>
      ${txt(x+60,i===0?122:88,'E_C',8,'#85cbe8','start')}${txt(x+60,162,'E_V',8,'#d28be7','start')}
      <path d="M${x} ${i===0?122:88}V154" stroke="#f1c56b" stroke-width="2" stroke-dasharray="3 3"/>
      ${txt(x,i===0?142:124,['E_g 약 1.1 eV','E_g 약 3.3 eV','E_g 약 3.4 eV'][i],9,'#f1c56b')}
      ${txt(x,184,['임계 전계 기준','임계 전계 큼 · 고전압·고온','임계 전계 큼 · 고주파'][i],8,'#dcecf0')}
      ${txt(x,200,['범용 전력 소자','SiC MOSFET','GaN HEMT'][i],8,'#9bb7c5')}`).join('')}
    ${txt(370,240,'임계 전계가 크면 같은 항복전압을 더 얇고 높은 도핑의 드리프트층으로 견딘다',9,'#8eaab9')}`),

  'm9-l5': lesson => frame(lesson, `
    ${txt(184,30,'열은 접합에서 바깥으로 흐름',11,'#f1c56b')}${txt(553,30,'안전 동작 영역 SOA',11,'#71e0cc')}
    ${[[40,'접합','#8a4e48'],[122,'케이스','#526c7e'],[204,'방열판','#3b7480'],[286,'공기','#315642']].map(([x,label,fill])=>`<rect x="${x}" y="84" width="64" height="58" fill="${fill}" stroke="#95aeb8"/>${txt(x+32,118,label,9,'#f1f5f6')}`).join('')}
    ${arrow(106,113,120,113,'#f1c56b')}${arrow(188,113,202,113,'#f1c56b')}${arrow(270,113,284,113,'#f1c56b')}
    ${txt(72,162,'T_j',9,'#f1c56b')}${txt(154,162,'R_θJC',8,'#9bb7c5')}${txt(236,162,'R_θCA',8,'#9bb7c5')}${txt(318,162,'T_a',9,'#71e0cc')}
    ${txt(195,196,'T_j ≈ T_a + P_loss × R_θJA',10,'#f1c56b')}
    <path d="M410 52V204H688" fill="none" stroke="#7894a5"/>
    <path d="M410 78H512C560 78 600 104 632 142L648 204H410Z" fill="#19b5a5" opacity=".14"/>
    <path d="M410 78H512C560 78 600 104 632 142L648 204" fill="none" stroke="#d28be7" stroke-width="3"/>
    ${txt(462,68,'전류 한계',8,'#d9a8ea')}${txt(598,96,'전력·열 한계',8,'#d9a8ea')}
    ${txt(656,150,'전압 한계',8,'#d9a8ea','start')}
    ${txt(500,140,'안전 영역',10,'#71e0cc')}
    ${txt(688,222,'전압 →',8,'#9bb7c5','end')}${txt(416,62,'전류',8,'#9bb7c5','start')}
    ${txt(370,246,'전압이 클수록 허용 전류는 작아진다 · 열 한계와 전압·전류 한계를 함께 본다',9,'#8eaab9')}`),

  'm10-l1': lesson => frame(lesson, `
    ${txt(370,34,'빛을 받으면 전자와 정공 한 쌍이 생김',12,'#71e0cc')}
    <path d="M95 91H650M95 178H650" stroke="#668ba0" stroke-width="3"/>
    ${txt(110,81,'전도대 E_C',10,'#85cbe8','start')}${txt(110,199,'가전자대 E_V',10,'#71e0cc','start')}
    <circle cx="188" cy="91" r="7" fill="#85cbe8"/><text x="188" y="95" fill="#0b2032" font-size="9" text-anchor="middle">e⁻</text>
    <circle cx="188" cy="178" r="7" fill="#d9afe7"/><text x="188" y="182" fill="#0b2032" font-size="9" text-anchor="middle">h⁺</text>
    ${txt(210,86,'전자',9,'#85cbe8','start')}${txt(210,193,'정공',9,'#d9afe7','start')}
    ${arrow(188,168,188,102,'#f1c56b',2)}
    ${arrow(330,222,215,190,'#f1c56b',2)}${txt(345,228,'광자 hν ≥ E_g',10,'#f1c56b','start')}
    ${arrow(470,178,470,91,'#19b5a5',1.6)}${arrow(470,91,470,178,'#19b5a5',1.6)}
    ${txt(488,140,'E_g (금지대)',10,'#71e0cc','start')}
    ${txt(370,242,'광자 에너지가 밴드갭 이상일 때 흡수되어 전자-정공 쌍이 생긴다',9,'#8eaab9')}`),

  'm10-l2': lesson => frame(lesson, `
    ${txt(183,34,'빛이 전하를 갈라 외부로 보냄',10,'#71e0cc')}${txt(552,34,'태양전지 전류-전압 곡선',10,'#d9afe7')}
    <rect x="49" y="57" width="286" height="143" fill="#10283b" stroke="#31536b"/><rect x="64" y="98" width="112" height="70" fill="#315e78"/><rect x="176" y="98" width="68" height="70" fill="#76537d"/><rect x="244" y="98" width="76" height="70" fill="#1d536c"/>
    ${txt(119,135,'p형 (+)',9,'#eef5f5')}${txt(210,135,'접합',9,'#f2e8f3')}${txt(282,135,'n형 (−)',9,'#eef5f5')}
    ${arrow(208,85,208,101,'#f1c56b')}${txt(208,81,'빛',8,'#f1c56b')}
    ${arrow(195,143,122,143,'#d9afe7')}${arrow(222,155,285,155,'#85cbe8')}
    ${txt(122,160,'정공',7,'#d9afe7')}${txt(285,160,'전자',7,'#85cbe8')}
    <path d="M122 168V188H287V168" fill="none" stroke="#19b5a5"/><rect x="184" y="179" width="42" height="18" fill="#153a52" stroke="#f1c56b"/>${txt(205,192,'부하',7,'#f1c56b')}
    <path d="M397 61V199H683" stroke="#7894a5" fill="none"/>
    <path d="M414 78C491 78 546 78 565 84S583 118 588 166S594 194 600 199" fill="none" stroke="#19b5a5" stroke-width="2.5"/>
    <circle cx="414" cy="78" r="5" fill="#85cbe8"/>${txt(424,72,'I_SC 단락전류',8,'#85cbe8','start')}
    <circle cx="600" cy="199" r="5" fill="#d9afe7"/>${txt(600,218,'V_OC 개방전압',8,'#d9afe7')}
    <circle cx="575" cy="110" r="5" fill="#f1c56b"/>${txt(579,105,'최대 전력점',8,'#f1c56b','start')}
    ${txt(677,218,'전압 →',8,'#9bb7c5','end')}${txt(404,70,'전류',8,'#9bb7c5','start')}`),

  'm10-l3': lesson => frame(lesson, `
    ${txt(370,30,'활성층의 빛을 거울 사이에서 키움',11,'#71e0cc')}
    <rect x="140" y="58" width="460" height="12" fill="#f1c56b"/>${txt(370,52,'p 전극 (+)',8,'#f1c56b')}
    <rect x="92" y="70" width="556" height="105" fill="#173b54" stroke="#416b82"/>
    ${txt(370,90,'p 클래딩',9,'#85cbe8')}
    <rect x="92" y="98" width="556" height="40" fill="#8b5d36" stroke="#f1c56b"/>
    ${txt(370,123,'활성층',11,'#f2dfc7')}
    ${txt(370,163,'n 클래딩',9,'#71e0cc')}
    <rect x="140" y="175" width="460" height="12" fill="#85cbe8"/>${txt(370,200,'n 전극 (−)',8,'#85cbe8')}
    <rect x="92" y="70" width="19" height="105" fill="#d9afe7"/><rect x="629" y="70" width="19" height="105" fill="#d9afe7" opacity=".55"/>
    ${txt(101,64,'반사면',8,'#d9afe7')}${txt(638,64,'부분 반사',8,'#d9afe7')}
    ${arrow(250,58,250,95,'#f1c56b',1.8)}${arrow(490,58,490,95,'#f1c56b',1.8)}${txt(370,84,'주입 전류',8,'#f1c56b')}
    ${arrow(125,112,605,112,'#f1c56b',2)}${arrow(605,128,125,128,'#f1c56b',1.5)}
    ${arrow(648,118,695,118,'#19b5a5',2.5)}${txt(695,108,'출력빛',8,'#71e0cc','end')}
    ${txt(370,242,'유도방출과 공진이 위상이 맞는 빛을 골라 키운다',9,'#8eaab9')}`),

  'm10-l4': lesson => frame(lesson, `
    ${txt(183,34,'역전계에서 빛이 전하를 만듦',10,'#71e0cc')}${txt(552,34,'충격 이온화 연쇄 (전하 증배)',10,'#d9afe7')}
    <rect x="48" y="58" width="284" height="145" fill="#10283b" stroke="#31536b"/>
    <rect x="62" y="104" width="69" height="57" fill="#315e78"/><rect x="131" y="104" width="133" height="57" fill="#76537d"/><rect x="264" y="104" width="54" height="57" fill="#1d536c"/>
    ${txt(96,137,'p (−)',10,'#e8f0f3')}${txt(197,125,'증배 영역',8,'#f2e8f3')}${txt(197,148,'e⁻ e⁻ e⁻',8,'#f1c56b')}${txt(290,137,'n (+)',10,'#e8f0f3')}
    ${arrow(197,78,197,101,'#f1c56b')}${txt(197,74,'광자',8,'#f1c56b')}
    ${arrow(237,157,281,157,'#85cbe8')}${txt(259,172,'전자',7,'#85cbe8')}
    ${arrow(160,157,110,157,'#d9afe7')}${txt(135,172,'정공',7,'#d9afe7')}
    ${txt(187,192,'큰 역바이어스 (항복 직전)',8,'#d9afe7')}
    <circle cx="430" cy="128" r="9" fill="#85cbe8"/><text x="430" y="132" fill="#0b2032" font-size="9" text-anchor="middle">e⁻</text>
    ${txt(430,152,'1차 전자',8,'#85cbe8')}
    ${arrow(442,118,500,88,'#f1c56b',1.8)}${arrow(442,138,500,168,'#f1c56b',1.8)}
    ${[88,168].map(y=>`<circle cx="512" cy="${y}" r="8" fill="#85cbe8"/><text x="512" y="${y+3}" fill="#0b2032" font-size="8" text-anchor="middle">e⁻</text><circle cx="512" cy="${y+(y<128?-22:22)}" r="8" fill="#d9afe7"/><text x="512" y="${y+(y<128?-19:25)}" fill="#0b2032" font-size="8" text-anchor="middle">h⁺</text>`).join('')}
    ${txt(512,128,'충격 이온화',8,'#f1c56b')}
    ${arrow(524,80,585,62,'#71e0cc',1.6)}${arrow(524,96,585,108,'#71e0cc',1.6)}${arrow(524,160,585,150,'#71e0cc',1.6)}${arrow(524,176,585,196,'#71e0cc',1.6)}
    ${[62,108,150,196].map(y=>`<circle cx="598" cy="${y}" r="7" fill="#71e0cc"/><text x="598" y="${y+3}" fill="#0b2032" font-size="8" text-anchor="middle">e⁻</text>`).join('')}
    ${txt(640,128,'증배',9,'#71e0cc')}${txt(640,144,'이득 M',8,'#71e0cc')}
    ${txt(370,241,'역전계가 전하를 가속해 새 쌍을 만들며 신호를 키운다',9,'#8eaab9')}`),

  'm10-l5': lesson => frame(lesson, `
    ${txt(185,30,'CMOS 픽셀 적층',11,'#71e0cc')}${txt(540,30,'CCD 전하 이동',11,'#d9afe7')}
    <rect x="48" y="44" width="274" height="170" fill="#10283b" stroke="#31536b"/>
    <rect x="76" y="54" width="218" height="18" fill="#45596e"/>${txt(185,67,'마이크로렌즈',8,'#e2edf1')}
    <rect x="76" y="74" width="218" height="16" fill="#7a4a6e"/>${txt(185,86,'컬러필터 (R/G/B)',8,'#f2e8f3')}
    <rect x="98" y="93" width="174" height="42" fill="#1d536c"/>${txt(185,118,'포토다이오드',9,'#e2edf1')}
    <rect x="98" y="139" width="174" height="16" fill="#d28be7"/>${txt(185,151,'전하 전달 게이트',8,'#fff0ff')}
    <rect x="98" y="159" width="83" height="24" fill="#315e78"/>${txt(139,175,'부동 확산 FD',7,'#e2edf1')}
    <rect x="189" y="159" width="83" height="24" fill="#315e78"/>${txt(230,175,'읽기 트랜지스터',7,'#e2edf1')}
    ${arrow(185,38,185,52,'#f1c56b')}${txt(200,42,'빛',8,'#f1c56b','start')}
    ${arrow(185,128,150,157,'#85cbe8')}
    ${[372,452,532].map((x,i)=>`<rect x="${x}" y="66" width="66" height="34" fill="#153a52" stroke="#31536b"/><rect x="${x+10}" y="78" width="46" height="14" fill="#f1c56b" opacity="${0.35+i*0.25}"/>${txt(x+33,60,'게이트 '+(i+1),7,'#9bb7c5')}`).join('')}
    ${arrow(442,83,448,83,'#71e0cc',2)}${arrow(522,83,528,83,'#71e0cc',2)}${arrow(602,83,640,83,'#71e0cc',2)}
    ${txt(655,87,'출력단',8,'#71e0cc','start')}
    ${txt(540,122,'전하 패킷을 게이트마다 옮겨 공통 출력단에서 읽음',8,'#8eaab9')}
    <rect x="372" y="142" width="130" height="34" fill="#153a52" stroke="#19b5a5"/>${txt(437,163,'행 선택 (입력)',8,'#dcecf0')}
    ${arrow(368,159,326,159,'#19b5a5',2)}
    <rect x="542" y="142" width="130" height="34" fill="#153a52" stroke="#d28be7"/>${txt(607,163,'열 읽기 회로',8,'#dcecf0')}
    ${arrow(326,196,538,196,'#71e0cc',2)}${txt(432,210,'픽셀 출력 신호',8,'#71e0cc')}
    ${txt(370,242,'CCD는 전하를 옮겨 읽고, CMOS는 픽셀 안에서 신호로 바꿔 읽는다',9,'#8eaab9')}`),

  'm11-l1': lesson => frame(lesson, `
    ${txt(370,28,'1T1C DRAM 셀: 전하 공유와 감지',12,'#71e0cc')}
    <rect x="62" y="42" width="126" height="26" fill="#153a52" stroke="#19b5a5"/>${txt(125,59,'프리차지 V_DD/2',8,'#dcecf0')}
    <path d="M125 68V202" stroke="#71e0cc" stroke-width="2"/>${txt(108,140,'BL',9,'#71e0cc','end')}
    <path d="M125 128H248" stroke="#7894a5" stroke-width="1.5"/>${arrow(150,118,225,118,'#f1c56b',1.8)}${txt(188,110,'전하 공유',8,'#f1c56b')}
    <path d="M180 95H285" stroke="#d28be7" stroke-width="2"/>${txt(172,99,'WL',9,'#d9afe7','end')}
    <path d="M285 95V110" stroke="#d28be7" stroke-width="2"/>
    <rect x="248" y="110" width="74" height="36" fill="#153a52" stroke="#f1c56b"/>${txt(285,132,'접근 T',8,'#f1c56b')}
    <path d="M322 128H428" stroke="#7894a5" stroke-width="1.5"/>
    <path d="M428 104V152M444 104V152" stroke="#85cbe8" stroke-width="3"/>
    ${txt(436,92,'저장 축전기',8,'#85cbe8')}
    <path d="M444 128H545V178" stroke="#7894a5" stroke-width="1.5" fill="none"/>
    <path d="M525 178H565M533 186H557M541 194H549" stroke="#9bb7c5" stroke-width="2"/>
    ${txt(545,212,'접지 (플레이트)',8,'#9bb7c5')}
    <rect x="185" y="186" width="150" height="34" fill="#153a52" stroke="#19b5a5"/>${txt(260,207,'센스 증폭기',9,'#dcecf0')}
    <path d="M125 202H185" stroke="#7894a5" stroke-width="1.5"/>
    ${arrow(335,203,430,203,'#71e0cc',2)}${txt(442,207,'데이터 출력',8,'#71e0cc','start')}
    ${txt(370,248,'읽은 뒤 셀 전하를 복원하고, 주기적으로 리프레시한다',9,'#8eaab9')}`),

  'm11-l2': lesson => frame(lesson, `
    ${txt(370,28,'6T SRAM: 교차 결합 인버터와 접근 스위치',11,'#71e0cc')}
    <path d="M255 58H485" stroke="#f1c56b" stroke-width="2"/>${txt(370,50,'V_DD',9,'#f1c56b')}
    <path d="M300 58V125M440 58V125" stroke="#f1c56b" stroke-width="1.2"/>
    <path d="M255 222H485" stroke="#9bb7c5" stroke-width="2"/>${txt(370,240,'GND',9,'#9bb7c5')}
    <path d="M300 165V222M440 165V222" stroke="#9bb7c5" stroke-width="1.2"/>
    <path d="M120 62V228M620 62V228" stroke="#71e0cc" stroke-width="1.5"/>
    ${txt(120,54,'BL',9,'#71e0cc')}${txt(620,54,'BL̅',9,'#d9afe7')}
    <path d="M120 92H620" stroke="#d28be7" stroke-width="1.5"/>${txt(632,96,'WL',9,'#d9afe7','start')}
    <rect x="98" y="125" width="44" height="40" fill="#153a52" stroke="#f1c56b"/>${txt(120,149,'M5',8,'#f1c56b')}
    <rect x="598" y="125" width="44" height="40" fill="#153a52" stroke="#f1c56b"/>${txt(620,149,'M6',8,'#f1c56b')}
    <path d="M120 92V125M620 92V125" stroke="#d28be7" stroke-width="1.5"/>
    <rect x="255" y="125" width="90" height="40" fill="#153a52" stroke="#19b5a5"/>${txt(300,142,'INV1',8,'#dcecf0')}${txt(300,157,'입력→출력',7,'#9bb7c5')}
    <rect x="395" y="125" width="90" height="40" fill="#153a52" stroke="#19b5a5"/>${txt(440,142,'INV2',8,'#dcecf0')}${txt(440,157,'입력→출력',7,'#9bb7c5')}
    <path d="M142 145H230M230 145H255M485 145H510M510 145H598" stroke="#7894a5" stroke-width="1.5"/>
    <circle cx="230" cy="145" r="4" fill="#71e0cc"/><circle cx="510" cy="145" r="4" fill="#d9afe7"/>
    ${txt(230,132,'Q',10,'#71e0cc')}${txt(510,132,'Q̅',10,'#d9afe7')}
    <path d="M510 145V105H300V125" stroke="#d9afe7" stroke-width="1.2" fill="none"/>
    <path d="M230 145V192H440V165" stroke="#71e0cc" stroke-width="1.2" fill="none"/>
    ${txt(370,205,'전원이 유지되는 동안 두 상태 중 하나를 지킨다',9,'#8eaab9')}`),


  'm11-l3': lesson => frame(lesson, `
    ${txt(215,28,'플래시 셀 단면',11,'#71e0cc')}${txt(585,28,'문턱전압 이동',11,'#f1c56b')}
    <rect x="70" y="48" width="290" height="28" fill="#6f8192" stroke="#a9c4d0"/>${txt(215,66,'제어 게이트',9,'#f0f5f6')}
    <rect x="70" y="76" width="290" height="10" fill="#31536b"/>
    <rect x="70" y="86" width="290" height="24" fill="#75547e" stroke="#b891c2"/>${txt(215,102,'전하 저장층',8,'#f3e9f5')}
    ${[110,150,190,230,270,310].map(x=>`<circle cx="${x}" cy="98" r="3" fill="#f1c56b"/>`).join('')}
    <rect x="70" y="110" width="290" height="10" fill="#d28be7"/>${txt(215,118,'터널 절연막',7,'#fff0ff')}
    <rect x="70" y="120" width="290" height="78" fill="#1d536c" stroke="#477d94"/>
    <rect x="82" y="140" width="78" height="58" fill="#19b5a5"/>${txt(121,166,'소스 n⁺',8,'#092032')}
    <rect x="270" y="140" width="78" height="58" fill="#19b5a5"/>${txt(309,166,'드레인 n⁺',8,'#092032')}
    ${txt(215,152,'채널',8,'#dcecef')}
    ${arrow(185,140,185,114,'#f1c56b',2)}${txt(178,132,'프로그램: 전자 주입',7,'#f1c56b','end')}
    ${arrow(245,114,245,140,'#85cbe8',2)}${txt(252,132,'소거: 전자 제거',7,'#85cbe8','start')}
    <path d="M470 58V198H700" stroke="#7894a5" fill="none" stroke-width="1.5"/>
    ${txt(462,66,'전류',8,'#9bb7c5','end')}${txt(700,216,'게이트 전압 →',8,'#9bb7c5','end')}
    <path d="M492 196C530 196 545 190 558 150S575 82 600 78" fill="none" stroke="#71e0cc" stroke-width="2.5"/>
    <path d="M562 196C600 196 615 190 628 150S645 82 670 78" fill="none" stroke="#f1c56b" stroke-width="2.5"/>
    ${txt(548,214,'V_T 낮음',8,'#71e0cc')}${txt(638,214,'V_T 높음',8,'#f1c56b')}
    ${arrow(565,120,625,120,'#f1c56b',1.8)}${txt(595,110,'전하 많음',7,'#f1c56b')}
    ${txt(370,244,'가둔 전하가 문턱전압을 이동시키고, 전원이 꺼져도 남는다',9,'#8eaab9')}`),

  'm11-l4': lesson => frame(lesson, `
    ${txt(140,30,'ReRAM',11,'#71e0cc')}${txt(370,30,'PCM',11,'#f1c56b')}${txt(600,30,'MRAM',11,'#d9afe7')}
    ${[30,260,490].map(x=>`<rect x="${x}" y="42" width="220" height="172" fill="#10283b" stroke="#31536b"/>`).join('')}
    <rect x="58" y="62" width="72" height="14" fill="#526c7e"/><rect x="58" y="140" width="72" height="14" fill="#526c7e"/>
    <path d="M94 76V100M94 122V140" stroke="#f1c56b" stroke-width="4" stroke-dasharray="3 3"/>
    ${txt(94,172,'HRS · 끊김',8,'#9bb7c5')}
    <rect x="150" y="62" width="72" height="14" fill="#526c7e"/><rect x="150" y="140" width="72" height="14" fill="#526c7e"/>
    <path d="M186 76V140" stroke="#f1c56b" stroke-width="5"/>
    ${txt(186,172,'LRS · 이어짐',8,'#f1c56b')}
    ${arrow(132,108,146,108,'#71e0cc',1.8)}${txt(140,98,'set',7,'#71e0cc')}${arrow(146,124,132,124,'#d9afe7',1.8)}${txt(140,138,'reset',7,'#d9afe7')}
    ${txt(140,196,'필라멘트 형성·파괴',8,'#8eaab9')}
    <rect x="288" y="62" width="72" height="14" fill="#526c7e"/><rect x="288" y="140" width="72" height="14" fill="#526c7e"/>
    <rect x="288" y="76" width="72" height="64" fill="#703f61"/>
    ${[[305,92],[330,86],[348,104],[312,120],[340,128]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="3" fill="#f2e8f3"/>`).join('')}
    ${txt(324,172,'비정질 · 높은 R',8,'#9bb7c5')}
    <rect x="380" y="62" width="72" height="14" fill="#526c7e"/><rect x="380" y="140" width="72" height="14" fill="#526c7e"/>
    <rect x="380" y="76" width="72" height="64" fill="#1d536c"/>
    ${[392,410,428].map(x=>[90,108,126].map(y=>`<circle cx="${x}" cy="${y}" r="3" fill="#71e0cc"/>`).join('')).join('')}
    ${txt(416,172,'결정질 · 낮은 R',8,'#71e0cc')}
    ${txt(370,196,'상변화에 따른 저항 차이',8,'#8eaab9')}
    <path d="M545 56H575M545 150H575" stroke="#526c7e" stroke-width="5"/>
    <rect x="522" y="62" width="76" height="26" fill="#173b54" stroke="#536f82"/>${arrow(560,84,560,66,'#d9afe7',2)}
    <rect x="522" y="88" width="76" height="10" fill="#d28be7"/>
    <rect x="522" y="98" width="76" height="26" fill="#173b54" stroke="#536f82"/>${arrow(560,120,560,102,'#d9afe7',2)}
    ${txt(560,140,'평행 · 낮은 R',8,'#71e0cc')}
    <path d="M650 56H680M650 150H680" stroke="#526c7e" stroke-width="5"/>
    <rect x="627" y="62" width="76" height="26" fill="#173b54" stroke="#536f82"/>${arrow(665,66,665,84,'#d9afe7',2)}
    <rect x="627" y="88" width="76" height="10" fill="#d28be7"/>
    <rect x="627" y="98" width="76" height="26" fill="#173b54" stroke="#536f82"/>${arrow(665,120,665,102,'#d9afe7',2)}
    ${txt(665,140,'반평행 · 높은 R',8,'#f1c56b')}
    ${txt(613,172,'자유층 · 터널 장벽 · 기준층',7,'#9bb7c5')}
    ${txt(600,196,'자화 방향에 따른 저항 차이',8,'#8eaab9')}
    ${txt(370,242,'세 소자 모두 두 저항 상태를 기준값과 비교해 읽는다',9,'#8eaab9')}`),


  'm11-l5': lesson => frame(lesson, `
    ${txt(370,28,'메모리 어레이: 행·열 선택과 감지',12,'#71e0cc')}
    <rect x="42" y="66" width="92" height="112" fill="#153a52" stroke="#19b5a5"/>
    ${txt(88,116,'행',9,'#dcecf0')}${txt(88,132,'디코더',9,'#dcecf0')}
    ${[80,110,140,170].map((y,i)=>`<path d="M134 ${y}H520" stroke="${i===1?'#f1c56b':'#47677d'}" stroke-width="${i===1?2.5:1.2}"/>${txt(528,y+3,'WL'+(i+1),7,i===1?'#f1c56b':'#9bb7c5','start')}`).join('')}
    ${[200,270,340,410,480].map((x,i)=>`<path d="M${x} 58V196" stroke="#71e0cc" stroke-width="1.2"/>${txt(x,50,'BL'+(i+1),7,'#71e0cc')}`).join('')}
    ${[80,110,140,170].map(y=>[200,270,340,410,480].map(x=>`<circle cx="${x}" cy="${y}" r="4" fill="${y===110?'#f1c56b':'#85cbe8'}"/>`).join('')).join('')}
    ${txt(340,192,'교차점마다 셀',8,'#8eaab9')}
    <rect x="170" y="198" width="350" height="24" fill="#153a52" stroke="#19b5a5"/>${txt(345,214,'센스 증폭기',9,'#dcecf0')}
    <rect x="560" y="150" width="118" height="42" fill="#153a52" stroke="#d28be7"/>${txt(619,175,'열 선택기',9,'#dcecf0')}
    <path d="M520 210H590V192" stroke="#7894a5" stroke-width="1.5" fill="none"/>
    ${arrow(619,116,619,146,'#d9afe7',1.8)}${txt(619,108,'열 주소',8,'#d9afe7')}
    ${arrow(619,192,619,224,'#71e0cc',2)}${txt(619,240,'데이터 출력',8,'#71e0cc')}
    ${txt(280,244,'선택된 워드라인의 셀을 감지해 원하는 열만 내보낸다',9,'#8eaab9')}`),

  'm12-l1': lesson => frame(lesson, `
    ${txt(370,34,'게이트 스택의 얇은 층들',12,'#71e0cc')}
    <rect x="160" y="61" width="420" height="35" fill="#6f8192" stroke="#a9c4d0"/>${txt(370,84,'금속 게이트 (+)',10,'#f0f5f6')}
    <rect x="160" y="96" width="420" height="48" fill="#75547e" stroke="#b891c2"/>${txt(370,124,'고유전율 절연막 · high-k',10,'#f3e9f5')}
    <rect x="160" y="144" width="420" height="20" fill="#d28be7"/>${txt(370,159,'계면층',8,'#fff0ff')}
    <rect x="160" y="164" width="420" height="55" fill="#1d536c" stroke="#477d94"/>${txt(370,197,'실리콘 채널 (−)',10,'#dcecef')}
    ${[250,320,390,460].map(x=>`<circle cx="${x}" cy="154" r="4" fill="#f1c56b"/>`).join('')}
    ${txt(500,150,'계면 트랩',8,'#f1c56b','start')}
    ${arrow(206,52,206,168,'#f1c56b',1.5)}${txt(196,57,'전기장',8,'#f1c56b','end')}
    <path d="M545 70V160" stroke="#85cbe8" stroke-width="1.8" stroke-dasharray="4 3" marker-end="url(#sd-arrow)"/>
    ${txt(555,120,'누설 전류',8,'#85cbe8','start')}
    ${txt(370,241,'층 재료와 계면이 채널을 조절한다',9,'#8eaab9')}`),

  'm12-l2': lesson => frame(lesson, `
    ${txt(370,30,'노광 → 식각 → 이온 주입 → 어닐링',12,'#71e0cc')}
    ${[53,219,385,551].map(x=>`<rect x="${x}" y="44" width="135" height="56" fill="#153b54" stroke="#41677d"/>`).join('')}
    ${[120,286,452,618].map((x,i)=>`<circle cx="${x-45}" cy="60" r="10" fill="#19b5a5"/><text x="${x-45}" y="64" fill="#092333" font-size="9" text-anchor="middle">${i+1}</text>`).join('')}
    ${txt(132,88,'감광막·노광',9,'#e3edf0')}${txt(298,88,'식각',10,'#e3edf0')}${txt(464,88,'이온 주입',10,'#e3edf0')}${txt(630,88,'어닐링',10,'#e3edf0')}
    ${[188,354,520].map(x=>arrow(x,72,x+24,72,'#19b5a5',1.8)).join('')}
    <rect x="70" y="140" width="240" height="18" fill="#6f8192"/>${txt(190,153,'마스크',8,'#f0f5f6')}
    <rect x="150" y="140" width="80" height="18" fill="#0b2032"/>
    <rect x="70" y="158" width="240" height="62" fill="#1d536c" stroke="#477d94"/>${txt(190,208,'실리콘 웨이퍼',9,'#dcecef')}
    <path d="M150 158Q190 196 230 158Z" fill="#d28be7" opacity=".65"/>
    ${[170,190,210].map(x=>arrow(x,124,x,150,'#f1c56b',1.6)).join('')}${txt(190,120,'이온',8,'#f1c56b')}
    ${txt(190,236,'개구부 아래에 접합 영역 형성',8,'#8eaab9')}
    <path d="M400 128V216H680" fill="none" stroke="#7894a5"/>
    <path d="M412 140C470 146 520 168 565 192S635 210 672 212" fill="none" stroke="#19b5a5" stroke-width="2.5"/>
    <path d="M412 206H672" stroke="#f1c56b" stroke-dasharray="4 4"/>${txt(540,200,'배경 농도',8,'#f1c56b')}
    <path d="M600 128V216" stroke="#d28be7" stroke-dasharray="4 4"/>${txt(600,122,'접합 깊이',8,'#d9afe7')}
    ${txt(408,138,'농도',8,'#9bb7c5','start')}${txt(676,232,'깊이 →',8,'#9bb7c5','end')}
    ${txt(540,248,'도즈·에너지·어닐링이 깊이 분포를 정한다',8,'#8eaab9')}`),

  'm12-l3': lesson => frame(lesson, `
    ${txt(150,30,'BTI: 문턱 이동과 회복',11,'#71e0cc')}${txt(370,30,'핫캐리어: 온전류 저하',11,'#f1c56b')}${txt(590,30,'TDDB: 절연막 파괴',11,'#d9afe7')}
    ${[53,275,497].map(x=>`<path d="M${x+17} 52V196H${x+187}" fill="none" stroke="#536f82"/>`).join('')}
    <path d="M80 188C110 150 140 118 172 104" fill="none" stroke="#19b5a5" stroke-width="2.5"/>
    <path d="M172 104C190 122 205 140 228 150" fill="none" stroke="#71e0cc" stroke-width="2.5" stroke-dasharray="5 3"/>
    <path d="M172 52V196" stroke="#8eaab9" stroke-dasharray="3 4"/>${txt(172,46,'스트레스 중단',7,'#8eaab9')}
    ${txt(72,64,'ΔV_T',9,'#71e0cc','start')}${txt(118,128,'스트레스',8,'#71e0cc')}${txt(206,132,'회복',8,'#71e0cc')}
    <path d="M302 84C350 92 410 128 452 168" fill="none" stroke="#f1c56b" stroke-width="2.5" stroke-dasharray="6 3"/>
    ${txt(292,64,'I_on',9,'#f1c56b','start')}${txt(377,110,'계면 손상 누적',8,'#f1c56b')}
    <path d="M524 182H580V168H612V150H640V84" fill="none" stroke="#d28be7" stroke-width="2.5"/>
    <circle cx="640" cy="84" r="5" fill="#f1c56b"/>${txt(640,70,'파괴 지점',8,'#f1c56b')}
    ${txt(514,64,'누설',9,'#d9afe7','start')}${txt(575,160,'결함 누적',8,'#d9afe7')}
    ${txt(370,222,'가로축: 로그 스트레스 시간 →',9,'#9bb7c5')}
    ${txt(370,244,'열화 메커니즘마다 곡선 모양과 회복 여부가 다르다',9,'#8eaab9')}`),

  'm12-l4': lesson => frame(lesson, `
    ${txt(200,30,'I–V에서 문턱·기울기 읽기',11,'#71e0cc')}${txt(552,30,'C–V에서 표면 상태 읽기 (p형 기판)',11,'#d9afe7')}
    <path d="M65 52V202H347M397 52V202H679" stroke="#7894a5" fill="none"/>
    <path d="M81 190C150 189 195 184 222 162S252 96 288 70S322 58 340 54" fill="none" stroke="#19b5a5" stroke-width="2.5"/>
    <path d="M196 202L306 66" stroke="#f1c56b" stroke-width="1.8" stroke-dasharray="5 3"/>
    <circle cx="262" cy="112" r="4" fill="#f1c56b"/>
    <path d="M196 52V202" stroke="#8eaab9" stroke-dasharray="3 4"/>${txt(196,216,'V_T 절편',8,'#f1c56b')}
    ${txt(300,96,'접선 기울기 g_m',8,'#f1c56b','start')}
    ${txt(72,64,'I_D',9,'#9bb7c5','start')}${txt(343,218,'게이트 전압 V_G →',8,'#9bb7c5','end')}
    <path d="M414 76C472 76 497 81 519 103S541 165 570 181S627 188 661 188" fill="none" stroke="#d28be7" stroke-width="2.5"/>
    ${txt(404,64,'정전용량',8,'#9bb7c5','start')}${txt(676,218,'게이트 전압 →',8,'#9bb7c5','end')}
    ${txt(452,66,'축적',8,'#d9afe7')}${txt(532,128,'공핍',8,'#d9afe7')}${txt(622,176,'반전',8,'#d9afe7')}
    <path d="M500 52V202" stroke="#8eaab9" stroke-dasharray="3 4"/>${txt(500,216,'V_FB',8,'#8eaab9')}
    ${txt(370,244,'측정 곡선에서 소자 변수를 추출한다',9,'#8eaab9')}`),

  'm12-l5': lesson => frame(lesson, `
    ${txt(150,30,'메시 구조',11,'#71e0cc')}${txt(370,30,'전계·운반자 분포',11,'#f1c56b')}${txt(590,30,'실측과 비교',11,'#d9afe7')}
    <rect x="63" y="52" width="174" height="140" fill="#10283b" stroke="#31536b"/>
    ${[63,92,121,150,179,208,237].map(x=>`<path d="M${x} 52V192" stroke="#31536b"/>`).join('')}
    ${[52,80,108,136,164,192].map(y=>`<path d="M63 ${y}H237" stroke="#31536b"/>`).join('')}
    ${[136,143,150,157,164].map(x=>`<path d="M${x} 108V164" stroke="#19b5a5"/>`).join('')}
    ${[115,122,129,136,143,150,157].map(y=>`<path d="M121 ${y}H179" stroke="#19b5a5"/>`).join('')}
    <rect x="121" y="66" width="58" height="28" fill="#6f8192"/>${txt(150,84,'게이트',8,'#f0f5f6')}
    ${txt(92,130,'소스',8,'#85cbe8')}${txt(208,130,'드레인',8,'#85cbe8')}
    ${txt(150,208,'전계가 몰리는 곳은 촘촘하게',8,'#8eaab9')}
    <rect x="283" y="52" width="174" height="140" fill="#10283b" stroke="#31536b"/>
    <ellipse cx="370" cy="120" rx="62" ry="42" fill="#d28be7" opacity=".35"/>
    <ellipse cx="370" cy="120" rx="40" ry="27" fill="#f1c56b" opacity=".45"/>
    <ellipse cx="370" cy="120" rx="18" ry="12" fill="#19b5a5" opacity=".7"/>
    ${txt(370,124,'채널',8,'#0b2032')}${txt(370,208,'해석 결과 분포',8,'#8eaab9')}
    <path d="M507 52V192H677" fill="none" stroke="#536f82"/>
    <path d="M517 180C555 178 585 160 612 118S652 72 670 64" fill="none" stroke="#19b5a5" stroke-width="2.5"/>
    <path d="M517 184C560 182 592 168 620 130S656 84 672 76" fill="none" stroke="#d28be7" stroke-width="2.5" stroke-dasharray="5 3"/>
    ${txt(585,96,'실측',8,'#71e0cc')}${txt(630,140,'시뮬레이션',8,'#d9afe7')}
    ${txt(590,208,'어긋나면 파라미터 보정',8,'#8eaab9')}
    ${arrow(250,122,276,122,'#19b5a5',2)}${arrow(470,122,496,122,'#19b5a5',2)}
    <path d="M590 226H150V198" fill="none" stroke="#f1c56b" stroke-width="1.8" marker-end="url(#sd-gold)"/>
    ${txt(370,242,'보정 피드백: 실측 오차를 모델로 되돌린다',9,'#f1c56b')}`)
};
