// 여주대학교 AI•반도체시스템과 FAQ 챗봇 (서버 없이 브라우저에서 동작)
// 답변 내용은 학과 홈페이지(ai.yit.ac.kr)에 공개된 정보를 바탕으로 작성했습니다.
// 입학전형·모집인원·장학금 등 변동 정보는 공식 모집요강 확인을 안내합니다.

const FAQ = [
  {
    keywords: ["학과 소개", "어떤 학과", "학과소개", "무슨 과", "소개"],
    answer:
      "여주대학교 AI•반도체시스템과는 \"AI를 배우고, 직접 만드는 학과\"입니다. 🎓\n\n" +
      "Python부터 웹·앱, AI 콘텐츠, VR/AR, 3D 디지털 트윈까지 배우고, 배운 기술로 바로 결과물을 만드는 실습 중심 학과예요.\n\n" +
      "홈페이지에서 설치 없이 브라우저로 바로 실행되는 3D·VR 학습 콘텐츠를 체험할 수 있습니다."
  },
  {
    keywords: ["교육과정", "무엇을 배우", "뭘 배우", "커리큘럼", "수업", "과목", "전공"],
    answer:
      "주요 학습 분야는 이렇습니다. 📚\n\n" +
      "• IT개론 — 4차 산업혁명 핵심 기술과 디지털 전환\n" +
      "• AI 개념 — Perceptron 등으로 AI 기본 원리 실습\n" +
      "• Python 프로그래밍 — AI·데이터 분석의 기반\n" +
      "• AI 웹프로그래밍 — HTML5, CSS3, JavaScript로 웹 서비스 제작\n" +
      "• AI 콘텐츠 활용 — AI 도구로 이미지·영상 콘텐츠 제작\n" +
      "• VR/XR — 3D·VR·XR 시뮬레이션\n" +
      "• PLC 이해와 원리, 정보처리산업기사, 전기기능사\n\n" +
      "홈페이지 \"기초부터 XR까지\"에서 추천 학습 순서를 확인할 수 있어요."
  },
  {
    keywords: ["python", "파이썬"],
    answer:
      "네, Python 프로그래밍을 배웁니다. 🐍\n\n" +
      "AI와 데이터 분석의 기반이 되는 Python 기초를 실습 중심으로 배우고, 홈페이지에 Python 게임 등 실습 콘텐츠도 공개돼 있어요."
  },
  {
    keywords: ["웹", "앱", "html", "javascript", "자바스크립트", "프론트엔드", "백엔드", "서버"],
    answer:
      "AI 웹프로그래밍 과목에서 HTML5, CSS3, JavaScript로 직접 웹 서비스를 만듭니다. 💻\n\n" +
      "졸업 후에는 프론트엔드·백엔드, AI 기능을 연동한 웹 서비스 개발자로 진출할 수 있어요."
  },
  {
    keywords: ["vr", "xr", "ar", "가상현실", "증강현실", "메타버스", "3d", "디지털 트윈", "디지털트윈"],
    answer:
      "VR/XR과 3D 디지털 트윈을 배웁니다. 🥽\n\n" +
      "홈페이지에서 반도체 8대공정, FAB 장비운용, 전기·컨베이어벨트, 전기배전반 등 산업 현장을 3D로 체험할 수 있고, 천문대·태양계 같은 콘텐츠도 있어요. 모두 설치 없이 브라우저에서 실행됩니다."
  },
  {
    keywords: ["반도체"],
    answer:
      "반도체 관련 3D 학습 콘텐츠가 홈페이지에 공개돼 있어요. 🏭\n\n" +
      "• 반도체 8대공정 디지털 트윈 — 공정 순서와 장비 흐름을 3D로 확인\n" +
      "• 반도체 장비운용 FAB — FAB 장비 운용을 3D로 체험\n" +
      "• 웨이퍼 제조 공정 콘텐츠\n\n" +
      "홈페이지 \"체험하기\"에서 바로 실행할 수 있습니다."
  },
  {
    keywords: ["plc", "전기", "배전반", "컨베이어"],
    answer:
      "PLC 이해와 원리, 전기기능사 관련 학습 콘텐츠가 있어요. ⚡\n\n" +
      "전기·컨베이어벨트 디지털 트윈과 전기배전반 3D 시뮬레이션으로 산업 현장을 직접 조작하며 배울 수 있습니다."
  },
  {
    keywords: ["자격증", "정보처리", "산업기사", "aice", "adsp", "인증"],
    answer:
      "홈페이지에서 안내하는 자격·인증은 이렇습니다. 🏅\n\n" +
      "• 정보처리산업기사 (Q-net)\n" +
      "• AICE AI 역량 인증\n" +
      "• SW 코딩역량 인증\n" +
      "• ADsP 데이터분석\n" +
      "• 전기기능사\n\n" +
      "정보처리산업기사와 전기기능사는 홈페이지에 단계별 문제 콘텐츠도 공개돼 있어요."
  },
  {
    keywords: ["진로", "취업", "졸업 후", "졸업후", "직업", "어디로"],
    answer:
      "졸업 후 진로는 다양합니다. 💼\n\n" +
      "• AI 소프트웨어개발자 — AI 서비스 개발·운영, 챗봇·음성인식·영상 분석\n" +
      "• 데이터 분석가 — 데이터 전처리, 통계 분석, 리포트 작성\n" +
      "• 웹·앱 개발자 — AI 기능을 연동한 웹 서비스\n" +
      "• AI 에듀테크 — 교육용 AI 콘텐츠, AI 챗봇, 학습 서비스\n" +
      "• AI + IoT — 스마트홈·스마트팩토리 등 센서 데이터 기반 AI 응용\n" +
      "• XR·게임 — AI 인터랙션, VR/AR 콘텐츠, 3D 경험 설계"
  },
  {
    keywords: ["입학", "모집", "지원", "수시", "정시", "전형", "원서"],
    answer:
      "입학 관련 정보는 홈페이지 \"모집요강\"에서 확인할 수 있어요. 📝\n\n" +
      "모집요강, 입시 상담, 장학 정보, 전년도 입시결과를 한 곳에서 볼 수 있습니다.\n\n" +
      "※ 모집인원·전형 일정 같은 구체적인 수치는 해마다 달라지므로, 공식 모집요강 또는 학교 공지를 꼭 확인해 주세요."
  },
  {
    keywords: ["장학", "등록금", "학비"],
    answer:
      "장학 정보는 홈페이지 \"모집요강\"의 장학정보 메뉴에서 확인할 수 있어요.\n\n" +
      "※ 장학금 종류와 금액은 해마다 달라질 수 있으니 공식 모집요강 또는 학교 공지를 확인해 주세요."
  },
  {
    keywords: ["기숙사", "생활관"],
    answer:
      "기숙사 정보는 홈페이지 \"모집요강\" 영역의 기숙사 메뉴에서 확인할 수 있어요. 입학 관련 정보와 함께 안내돼 있습니다."
  },
  {
    keywords: ["찾아오는", "위치", "주소", "교통", "어디에"],
    answer:
      "찾아오시는 길은 홈페이지 \"모집요강\" 영역의 \"찾아오시는 길\" 메뉴에서 확인할 수 있어요. 🗺️"
  },
  {
    keywords: ["교수", "교수진", "선생님"],
    answer:
      "교수진은 세 분입니다. 👨‍🏫\n\n" +
      "• 홍광희 교수 — AI웹서버프로그래밍, AI알고리즘, JAVA, SQL\n" +
      "• 박경배 교수 — AI웹프로그래밍, 가상현실 XR, AI콘텐츠\n" +
      "• 홍성준 교수 — AI에이전트 응용, 딥러닝, AI콘텐츠크리에이터"
  },
  {
    keywords: ["학생 홈페이지", "학생홈페이지", "포트폴리오", "프로젝트"],
    answer:
      "홈페이지 \"학생 홈페이지\"에서 내 홈페이지를 등록하고, 친구들의 프로젝트와 결과물을 구경할 수 있어요. 🌐"
  },
  {
    keywords: ["영상", "유튜브", "인스타", "instagram", "블로그", "sns", "홍보"],
    answer:
      "학과 홍보 영상은 홈페이지에서 볼 수 있고, Instagram·YouTube·블로그 링크도 홈페이지 하단에 있어요. 🎬"
  },
  {
    keywords: ["문의", "연락", "이메일", "상담", "전화"],
    answer:
      "문의는 gbpark@yit.ac.kr (Prof. 박경배)로 보내 주세요. ✉️\n\n" +
      "입시 상담은 홈페이지 \"모집요강\"의 입시 상담 문의 메뉴도 이용할 수 있어요."
  },
  {
    keywords: ["코딩 처음", "초보", "몰라도", "어렵", "수학", "기초 없"],
    answer:
      "걱정하지 않으셔도 돼요. 🌱\n\n" +
      "홈페이지 학습 콘텐츠가 \"기초부터 XR까지\" 추천 순서로 정리돼 있어 어느 단계부터든 시작할 수 있고, IT개론과 Python 기초부터 실습 중심으로 배웁니다."
  },
  {
    keywords: ["체험", "콘텐츠", "게임", "실습"],
    answer:
      "홈페이지에서 설치 없이 브라우저로 바로 실행되는 체험 콘텐츠가 많아요. 🎮\n\n" +
      "반도체 공정·FAB, 전기배전반 3D, 천문대·태양계, Python 게임, 3D GLB 뷰어, Genesis G80 3D 등 다양합니다. \"체험하기\"와 \"콘텐츠 더 보기\"를 눌러 보세요."
  },
  {
    keywords: ["안녕", "하이", "hello", "hi"],
    answer:
      "안녕하세요! 👋 여주대학교 AI•반도체시스템과 AI 상담원입니다.\n\n" +
      "학과 소개, 교육과정, 입학, 졸업 후 진로 등에 대해 질문해 주세요. 아래 빠른 질문 버튼을 눌러도 돼요."
  },
  {
    keywords: ["감사", "고마워", "고맙"],
    answer: "도움이 됐다면 다행이에요! 😊 다른 궁금한 점이 있으면 편하게 물어보세요."
  }
];

const FALLBACK =
  "죄송해요, 그 질문은 제가 아직 답을 준비하지 못했어요. 🙏\n\n" +
  "학과 소개, 교육과정, Python, VR/XR, 자격증, 졸업 후 진로, 입학 안내 같은 주제로 물어보시면 답할 수 있어요.\n\n" +
  "자세한 문의는 gbpark@yit.ac.kr (Prof. 박경배)로 보내 주세요.";

function normalize(text) {
  return text.toLowerCase().replace(/\s+/g, " ").trim();
}

function findAnswer(question) {
  const q = normalize(question);
  let best = null;
  let bestScore = 0;
  for (const item of FAQ) {
    let score = 0;
    for (const kw of item.keywords) {
      if (q.includes(kw.toLowerCase())) score += kw.length; // 긴 키워드일수록 강한 신호
    }
    if (score > bestScore) {
      bestScore = score;
      best = item;
    }
  }
  return best ? best.answer : FALLBACK;
}

// ---- 화면 동작 ----
if (typeof document !== "undefined") {
  const messages = document.getElementById("chatMessages");
  const form = document.getElementById("chatForm");
  const input = document.getElementById("messageInput");
  const sendButton = document.getElementById("sendButton");

  function addMessage(role, text) {
    const row = document.createElement("div");
    row.className = "msg " + role;
    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = text;
    row.appendChild(bubble);
    messages.appendChild(row);
    messages.scrollTop = messages.scrollHeight;
    return row;
  }

  function sendMessage(question) {
    const text = question.trim();
    if (!text || sendButton.disabled) return;

    addMessage("user", text);
    input.value = "";
    sendButton.disabled = true;
    sendButton.textContent = "답변 중…";

    const typing = addMessage("bot", "…");
    setTimeout(() => {
      typing.querySelector(".bubble").textContent = findAnswer(text);
      messages.scrollTop = messages.scrollHeight;
      sendButton.disabled = false;
      sendButton.textContent = "전송";
      input.focus();
    }, 450);
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    sendMessage(input.value);
  });

  input.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      form.requestSubmit();
    }
  });

  document.querySelectorAll("#quickButtons button").forEach((button) => {
    button.addEventListener("click", () => sendMessage(button.dataset.question));
  });

  addMessage(
    "bot",
    "안녕하세요! 👋\n여주대학교 AI•반도체시스템과 AI 상담원입니다.\n\n학과, 교육과정, 입학, 졸업 후 진로 등에 대해 질문해 주세요."
  );
}

if (typeof module !== "undefined") module.exports = { findAnswer, FAQ };
