// Interface text. Order: Hinglish, Hindi, English.
const T = {
  prototype: ["Prototype", "प्रोटोटाइप", "Prototype"],
  language: ["Bhasha", "भाषा", "Language"],
  tabLink: ["Link check", "लिंक जाँच", "Link check"],
  tabAi: ["Apna AI", "अपना AI", "Apna AI"],
  tabDocs: ["Documents", "दस्तावेज़", "Documents"],
  tabSet: ["Settings", "सेटिंग्स", "Settings"],
  linkTitle: ["Link kholne se pehle check karein", "लिंक खोलने से पहले जाँचें", "Check a link before you open it"],
  linkIntro: ["Naqli naam, chhupe address aur scam ke nishaan dhoondhta hai.", "नकली नाम, छिपे पते और ठगी के संकेत ढूँढता है।", "Looks for fake names, hidden addresses and signs of a scam."],
  linkLabel: ["Link yahan paste karein", "लिंक यहाँ पेस्ट करें", "Paste the link here"],
  online: ["Website se contact karke redirect bhi check karein. Website ko aapka IP address dikhega.", "वेबसाइट से संपर्क करके रीडायरेक्ट भी जाँचें। वेबसाइट को आपका IP पता दिखेगा।", "Also contact the website and follow redirects. The website will see your IP address."],
  check: ["Check karein", "जाँचें", "Check link"],
  makeQr: ["QR code banayein", "QR कोड बनाएँ", "Make QR code"],
  known_bad: ["⛔ Khatarnak: na kholein", "⛔ ख़तरनाक: न खोलें", "⛔ Known bad: do not open"],
  suspicious: ["⚠️ Shak hai: savdhan rahein", "⚠️ संदिग्ध: सावधान रहें", "⚠️ Suspicious: be careful"],
  no_known_issues: ["✓ Koi jaani-pehchani dikkat nahi mili", "✓ कोई ज्ञात समस्या नहीं मिली", "✓ No known issues found"],
  could_not_check: ["ⓘ Poora check nahi ho paya", "ⓘ पूरी जाँच नहीं हो पाई", "ⓘ Could not check fully"],
  notSafe: ["Iska matlab 100% safe nahi hai. Password ya OTP dene se pehle website ka naam khud dekhein.", "इसका मतलब 100% सुरक्षित नहीं है। पासवर्ड या OTP देने से पहले वेबसाइट का नाम ख़ुद देखें।", "This does not mean 100% safe. Check the site name yourself before giving a password or OTP."],
  site: ["Asli website", "असली वेबसाइट", "Real website"],
  path: ["Redirect ka raasta", "रीडायरेक्ट का रास्ता", "Redirect path"],
  qrRefused: ["Is link ka QR code nahi banaya gaya.", "इस लिंक का QR कोड नहीं बनाया गया।", "No QR code was made for this link."],
  qrAlt: ["Link ka QR code", "लिंक का QR कोड", "QR code for the link"],
  download: ["QR download karein", "QR डाउनलोड करें", "Download QR"],
  aiTitle: ["Apna AI se poochhein", "अपना AI से पूछें", "Ask Apna AI"],
  askLabel: ["Aapka sawaal", "आपका सवाल", "Your question"],
  useDocs: ["Mere documents se jawab dein", "मेरे दस्तावेज़ों से जवाब दें", "Answer from my documents"],
  preferCloud: ["Cloud model use karein (pehle permission maangega)", "क्लाउड मॉडल इस्तेमाल करें (पहले अनुमति माँगेगा)", "Use a cloud model (asks permission first)"],
  send: ["Bhejein", "भेजें", "Send"],
  stop: ["Rokein", "रोकें", "Stop"],
  clear: ["Chat saaf karein", "चैट साफ़ करें", "Clear chat"],
  ready: ["Local model taiyaar hai:", "लोकल मॉडल तैयार है:", "Local model ready:"],
  notReady: ["Koi local AI model nahi chal raha. ollama.com se Ollama install karein aur ek model download karein.", "कोई लोकल AI मॉडल नहीं चल रहा। ollama.com से Ollama इंस्टॉल करें और एक मॉडल डाउनलोड करें।", "No local AI model is running. Install Ollama from ollama.com and download a model."],
  local: ["isi computer par", "इसी कंप्यूटर पर", "on this computer"],
  cloudWord: ["cloud", "क्लाउड", "cloud"],
  sources: ["Source", "स्रोत", "Sources"],
  line: ["line", "पंक्ति", "line"],
  noDocs: ["Documents mein kuch nahi mila", "दस्तावेज़ों में कुछ नहीं मिला", "Nothing found in your documents"],
  denied: ["Kuch nahi bheja gaya.", "कुछ नहीं भेजा गया।", "Nothing was sent."],
  thinking: ["Soch raha hai…", "सोच रहा है…", "Thinking…"],
  stopped: ["Rok diya gaya.", "रोक दिया गया।", "Stopped."],
  docsTitle: ["Aapke documents", "आपके दस्तावेज़", "Your documents"],
  docsIntro: ["Sirf text files (PDF abhi nahi). Sab isi computer par rehta hai.", "केवल टेक्स्ट फ़ाइलें (PDF अभी नहीं)। सब इसी कंप्यूटर पर रहता है।", "Text files only (no PDF yet). Everything stays on this computer."],
  fileLabel: ["Files chunein", "फ़ाइलें चुनें", "Choose files"],
  private: ["Private: cloud ko kabhi na bhejein", "निजी: क्लाउड को कभी न भेजें", "Private: never send to the cloud"],
  privateWord: ["private", "निजी", "private"],
  remove: ["Hatayein", "हटाएँ", "Remove"],
  empty: ["Abhi koi document nahi hai.", "अभी कोई दस्तावेज़ नहीं है।", "No documents yet."],
  badFile: ["Yeh text file nahi hai ya bahut badi hai:", "यह टेक्स्ट फ़ाइल नहीं है या बहुत बड़ी है:", "Not a text file, or too large:"],
  setTitle: ["Settings", "सेटिंग्स", "Settings"],
  privacy: ["Privacy", "निजता", "Privacy"],
  modeLocal: ["Sirf local: kuch bhi cloud ko nahi jaata", "केवल लोकल: कुछ भी क्लाउड को नहीं जाता", "Local only: nothing goes to the cloud"],
  modeAsk: ["Cloud se pehle har baar poochhein", "क्लाउड से पहले हर बार पूछें", "Ask every time before using the cloud"],
  models: ["AI models", "AI मॉडल", "AI models"],
  refresh: ["Dobara check karein", "दोबारा जाँचें", "Check again"],
  off: ["nahi chal raha", "नहीं चल रहा", "not running"],
  configured: ["set hai", "सेट है", "configured"],
  apTitle: ["Cloud ko bhejein?", "क्लाउड को भेजें?", "Send this to the cloud?"],
  apWhere: ["Yahan jaayega:", "यहाँ जाएगा:", "It will go to:"],
  apHidden: ["Chhupaya gaya:", "छिपाया गया:", "Hidden first:"],
  apText: ["Bilkul yahi text bheja jaayega:", "ठीक यही टेक्स्ट भेजा जाएगा:", "Exactly this text will be sent:"],
  apNo: ["Na bhejein", "न भेजें", "Do not send"],
  apYes: ["Ek baar bhejein", "एक बार भेजें", "Send once"],
  noKey: ["Start karne par terminal mein jo poora private link dikhta hai, wahi kholein.", "शुरू करने पर टर्मिनल में जो पूरा निजी लिंक दिखता है, वही खोलें।", "Open the full private link that is shown in the terminal at start."],
  failed: ["Apna server se connection nahi hua.", "अपना सर्वर से कनेक्शन नहीं हुआ।", "Could not reach the Apna server."],
};
const LANGS = ["mix", "hi", "en"];
export const TAGS = { mix: "hi-Latn", hi: "hi", en: "en" };
let index = 0;
export function setLang(code) { index = Math.max(0, LANGS.indexOf(code)); }
export function t(key) { return T[key][index]; }

// Reasons and notes from the inspector: [Hinglish, Hindi]. English comes from the server.
// "%" is replaced by the details in the server's message.
const REASONS = {
  userinfo: ["'@' se pehle ka text asli website ka naam chhupata hai.", "'@' से पहले का टेक्स्ट असली वेबसाइट का नाम छिपाता है।"],
  ip_host: ["Website ke naam ki jagah number wala address hai.", "वेबसाइट के नाम की जगह नंबर वाला पता है।"],
  ip_obscured: ["Number wala address chhupa kar likha gaya hai.", "नंबर वाला पता छिपाकर लिखा गया है।"],
  punycode: ["Naam mein doosri bhasha ke akshar hain. Dhyan se padhein.", "नाम में दूसरी भाषा के अक्षर हैं। ध्यान से पढ़ें।"],
  mixed_script: ["Ek hi shabd mein alag-alag lipi ke akshar mile hue hain.", "एक ही शब्द में अलग-अलग लिपि के अक्षर मिले हुए हैं।"],
  lookalike: ["Naam % ki nakal jaisa hai.", "नाम % की नक़ल जैसा है।"],
  brand_in_subdomain: ["Naam mein % likha hai, lekin asli website alag hai.", "नाम में % लिखा है, लेकिन असली वेबसाइट अलग है।"],
  brand_in_domain: ["% ka naam use karta hai, lekin jaani-pehchani official site nahi hai.", "% का नाम इस्तेमाल करता है, लेकिन ज्ञात आधिकारिक साइट नहीं है।"],
  no_https: ["Connection encrypted nahi hai (http).", "कनेक्शन एन्क्रिप्टेड नहीं है (http)।"],
  odd_port: ["Asadharan port use karta hai.", "असामान्य पोर्ट इस्तेमाल करता है।"],
  shortener: ["Yeh short link hai, asli manzil chhupi hui hai.", "यह छोटा लिंक है, असली मंज़िल छिपी हुई है।"],
  deep_subdomain: ["Naam mein bahut saare sub-naam hain.", "नाम में बहुत सारे उप-नाम हैं।"],
  many_hyphens: ["Naam mein bahut saare '-' hain.", "नाम में बहुत सारे '-' हैं।"],
  bait_words: ["Scam mein aam shabd hain: %.", "ठगी में आम शब्द हैं: %।"],
  risky_file: ["Yeh program ya script file download karta hai.", "यह प्रोग्राम या स्क्रिप्ट फ़ाइल डाउनलोड करता है।"],
  downgrade: ["Yeh surakshit page se asurakshit page par le jaata hai.", "यह सुरक्षित पेज से असुरक्षित पेज पर ले जाता है।"],
  blocklist: ["Yeh blocklist % mein hai.", "यह ब्लॉकलिस्ट % में है।"],
};
const NOTES = {
  "No threat blocklist is loaded, so only pattern checks were made.": ["Koi blocklist load nahi hai, isliye sirf pattern check hue.", "कोई ब्लॉकलिस्ट लोड नहीं है, इसलिए केवल पैटर्न की जाँच हुई।"],
  "The website was not contacted.": ["Website se contact nahi kiya gaya.", "वेबसाइट से संपर्क नहीं किया गया।"],
  "Could not connect to the site.": ["Website se connection nahi hua.", "वेबसाइट से कनेक्शन नहीं हुआ।"],
  "The security certificate is not valid.": ["Website ka security certificate sahi nahi hai.", "वेबसाइट का सुरक्षा प्रमाणपत्र सही नहीं है।"],
  "The check took too long.": ["Check mein bahut time laga.", "जाँच में बहुत समय लगा।"],
  "It redirects too many times.": ["Yeh bahut baar redirect karta hai.", "यह बहुत बार रीडायरेक्ट करता है।"],
};
export function reason({ code, message }) {
  if (index === 2 || !REASONS[code]) return message;
  const detail = message.match(/'[^']+'/)?.[0] ?? message.match(/: ([^:]+)\.$/)?.[1] ?? "";
  const after = message.startsWith("After redirect: ") ? ["Redirect ke baad: ", "रीडायरेक्ट के बाद: "][index] : "";
  return after + REASONS[code][index].replace("%", () => detail);
}
export function note(message) { return NOTES[message]?.[index] ?? message; }
