/* Kamal Yojana Guide — Lightweight Vanilla JS (zero dependencies) */
(function () {
  "use strict";

  var lang = document.documentElement.getAttribute("lang") === "en-IN" ? "en" : "hi";

  /* 1. Mobile Navigation Drawer */
  var navToggle = document.querySelector("[data-nav-toggle]");
  var primaryNav = document.querySelector("[data-primary-nav]");
  if (navToggle && primaryNav) {
    navToggle.addEventListener("click", function () {
      var expanded = navToggle.getAttribute("aria-expanded") === "true";
      navToggle.setAttribute("aria-expanded", String(!expanded));
      primaryNav.classList.toggle("open", !expanded);
    });
  }

  /* 2. Interactive Eligibility Checker (100% client-side, zero data sent) */
  var quizForm = document.getElementById("eligibility-form");
  var quizResult = document.getElementById("eligibility-result");

  var COPY = {
    hi: {
      missing: "कृपया सभी 6 प्रश्नों के उत्तर चुनें ताकि सही जानकारी मिल सके।",
      eligTitle: "✅ प्रारंभिक जांच: आप संभावित रूप से पात्र दिखती हैं!",
      eligIntro: "आपके उत्तरों के अनुसार आप मुख्यमंत्री कर्मशील आत्मनिर्भर महिला लाभ योजना के मुख्य मानदंडों को पूरा करती हैं। अंतिम निर्णय जिला स्तरीय समिति के सत्यापन के बाद होता है।",
      eligSteps: [
        "अपने आधार कार्ड से लिंक मोबाइल नंबर सक्रिय रखें।",
        "बैंक खाते में आधार सीडिंग (NPCI / DBT मैपिंग) जांच लें।",
        "केवल आधिकारिक पोर्टल cmkamal.up.gov.in या नजदीकी CSC / ग्राम सचिवालय से निःशुल्क आवेदन करें।"
      ],
      prepTitle: "⚠️ तैयारी आवश्यक: आप वोटर लिस्ट जुड़ने के बाद पात्र हो सकती हैं",
      prepIntro: "योजना के लिए यूपी की मतदाता सूची (Voter List) में नाम या नए वोटर हेतु Form-6 रसीद का संदर्भ होना आवश्यक है।",
      prepSteps: [
        "यदि आपकी उम्र 18+ है और नाम वोटर लिस्ट में नहीं है, तो पहले Form-6 ऑनलाइन (voters.eci.gov.in) या BLO के माध्यम से जमा करें।",
        "Form-6 की पावती संख्या सुरक्षित रखें और पोर्टल पर दिशानिर्देश जांचकर आवेदन करें।"
      ],
      noTitle: "❌ प्रारंभिक जांच: वर्तमान दिशानिर्देशों में आप पात्र नहीं दिख रही हैं",
      noIntro: "आपके चयनित उत्तरों में से निम्न कारण(ओं) से आवेदन अस्वीकृत हो सकता है:",
      reasons: {
        gender: "यह योजना केवल महिलाओं के लिए है।",
        resident: "आवेदक का उत्तर प्रदेश का स्थायी निवासी होना अनिवार्य है।",
        age: "आयु सीमा 18 से 60 वर्ष के बीच निर्धारित है (आधिकारिक कट-ऑफ तिथि पोर्टल पर जांचें)।",
        family: "एक परिवार से केवल एक ही महिला इस योजना का लाभ ले सकती है।",
        excluded: "सरकारी सेवा/आउटसोर्सिंग/निर्वाचित जनप्रतिनिधि या आयकरदाता परिवार के सदस्य सामान्यतः पात्र नहीं हैं।"
      },
      checkedLabel: "दस्तावेज़ तैयार हैं"
    },
    en: {
      missing: "Please answer all 6 questions to get an accurate guidance summary.",
      eligTitle: "✅ Initial Check: You appear potentially eligible!",
      eligIntro: "Based on your answers, you meet the core eligibility conditions for the CM Kamal Yojana. Final approval depends on official verification by the district committee.",
      eligSteps: [
        "Keep the mobile number linked to your Aadhaar card active for OTP.",
        "Confirm your bank account has Aadhaar seeding (NPCI / DBT mapping) enabled.",
        "Apply only on the official portal cmkamal.up.gov.in or via CSC / Gram Sachivalaya."
      ],
      prepTitle: "⚠️ Preparation Needed: Complete Voter Registration (Form-6)",
      prepIntro: "Your name must appear on the Uttar Pradesh electoral roll, or you need a valid Form-6 submission reference as permitted by portal rules.",
      prepSteps: [
        "If you are 18+ and not on the voter list yet, submit Form-6 via voters.eci.gov.in or your local BLO.",
        "Save the Form-6 acknowledgement number and re-check the latest portal instruction before applying."
      ],
      noTitle: "❌ Initial Check: You may not be eligible under current guidelines",
      noIntro: "One or more of your answers conflict with published eligibility rules:",
      reasons: {
        gender: "This scheme is exclusively for women beneficiaries.",
        resident: "Applicants must be permanent residents of Uttar Pradesh.",
        age: "Applicants must be aged between 18 and 60 years (verify the official cutoff date on the portal).",
        family: "Only one woman per family is eligible to receive benefits.",
        excluded: "Income taxpayers, government/contractual/outsourced staff, or elected public representatives (and spouses) are generally excluded."
      },
      checkedLabel: "documents ready"
    }
  };

  if (quizForm && quizResult) {
    quizForm.addEventListener("submit", function (e) {
      e.preventDefault();
      var data = new FormData(quizForm);
      var keys = ["gender", "resident", "age", "voter", "family", "excluded"];
      var values = {};
      for (var i = 0; i < keys.length; i++) {
        var val = data.get(keys[i]);
        if (!val) {
          quizResult.hidden = false;
          quizResult.className = "quiz-result review";
          quizResult.innerHTML = "<p><strong>" + COPY[lang].missing + "</strong></p>";
          quizResult.scrollIntoView({ behavior: "smooth", block: "nearest" });
          return;
        }
        values[keys[i]] = val;
      }

      var c = COPY[lang];
      var fails = [];
      if (values.gender !== "yes") fails.push(c.reasons.gender);
      if (values.resident !== "yes") fails.push(c.reasons.resident);
      if (values.age !== "yes") fails.push(c.reasons.age);
      if (values.family !== "yes") fails.push(c.reasons.family);
      if (values.excluded !== "no") fails.push(c.reasons.excluded);

      var html = "";
      if (fails.length > 0) {
        quizResult.className = "quiz-result ineligible";
        html = "<h3>" + c.noTitle + "</h3><p>" + c.noIntro + "</p><ul>";
        for (var j = 0; j < fails.length; j++) {
          html += "<li>" + fails[j] + "</li>";
        }
        html += "</ul>";
      } else if (values.voter === "form6") {
        quizResult.className = "quiz-result review";
        html = "<h3>" + c.prepTitle + "</h3><p>" + c.prepIntro + "</p><ul>";
        for (var k = 0; k < c.prepSteps.length; k++) {
          html += "<li>" + c.prepSteps[k] + "</li>";
        }
        html += "</ul>";
      } else {
        quizResult.className = "quiz-result eligible";
        html = "<h3>" + c.eligTitle + "</h3><p>" + c.eligIntro + "</p><ul>";
        for (var m = 0; m < c.eligSteps.length; m++) {
          html += "<li>" + c.eligSteps[m] + "</li>";
        }
        html += "</ul>";
      }

      quizResult.hidden = false;
      quizResult.innerHTML = html;
      quizResult.scrollIntoView({ behavior: "smooth", block: "nearest" });
    });

    quizForm.addEventListener("reset", function () {
      quizResult.hidden = true;
      quizResult.innerHTML = "";
    });
  }

  /* 3. Interactive Document Checklist (saved locally in localStorage) */
  var checklistWrap = document.getElementById("doc-checklist");
  if (checklistWrap) {
    var boxes = checklistWrap.querySelectorAll('input[type="checkbox"][data-doc-id]');
    var progressFill = document.getElementById("doc-progress-fill");
    var progressText = document.getElementById("doc-progress-text");
    var storageKey = "cm_kamal_docs_v1";

    var saved = {};
    try {
      saved = JSON.parse(localStorage.getItem(storageKey) || "{}");
    } catch (err) {
      saved = {};
    }

    function updateProgress() {
      var total = boxes.length;
      var done = 0;
      for (var i = 0; i < total; i++) {
        if (boxes[i].checked) done++;
      }
      var pct = total ? Math.round((done / total) * 100) : 0;
      if (progressFill) progressFill.style.width = pct + "%";
      if (progressText) {
        progressText.textContent = done + " / " + total + " " + COPY[lang].checkedLabel + " (" + pct + "%)";
      }
    }

    for (var i = 0; i < boxes.length; i++) {
      var id = boxes[i].getAttribute("data-doc-id");
      if (saved[id]) boxes[i].checked = true;
      boxes[i].addEventListener("change", function (ev) {
        saved[ev.target.getAttribute("data-doc-id")] = ev.target.checked;
        try { localStorage.setItem(storageKey, JSON.stringify(saved)); } catch (err) {}
        updateProgress();
      });
    }
    updateProgress();

    var resetBtn = document.getElementById("doc-reset-btn");
    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        saved = {};
        try { localStorage.removeItem(storageKey); } catch (err) {}
        for (var j = 0; j < boxes.length; j++) boxes[j].checked = false;
        updateProgress();
      });
    }
  }

  /* 4. Phase / Business Tabs */
  var tabGroups = document.querySelectorAll("[data-tabs]");
  for (var t = 0; t < tabGroups.length; t++) {
    (function (group) {
      var btns = group.querySelectorAll("[role='tab']");
      var panels = group.querySelectorAll("[role='tabpanel']");
      for (var b = 0; b < btns.length; b++) {
        btns[b].addEventListener("click", function (ev) {
          var targetId = ev.currentTarget.getAttribute("aria-controls");
          for (var x = 0; x < btns.length; x++) {
            btns[x].setAttribute("aria-selected", String(btns[x] === ev.currentTarget));
          }
          for (var y = 0; y < panels.length; y++) {
            panels[y].hidden = panels[y].id !== targetId;
          }
        });
      }
    })(tabGroups[t]);
  }

  /* 5. Print & WhatsApp Share helpers */
  var printBtns = document.querySelectorAll("[data-print-page]");
  for (var p = 0; p < printBtns.length; p++) {
    printBtns[p].addEventListener("click", function () { window.print(); });
  }

  var waBtns = document.querySelectorAll("[data-share-wa]");
  for (var w = 0; w < waBtns.length; w++) {
    var text = waBtns[w].getAttribute("data-share-wa") + " " + window.location.href;
    waBtns[w].setAttribute("href", "https://wa.me/?text=" + encodeURIComponent(text));
  }
})();
