let recognition;
function startVoice() {
    if (!('webkitSpeechRecognition' in window)) {
        alert("Your browser does not support voice input.");
        return;
    }
    recognition = new webkitSpeechRecognition();
    recognition.lang = document.querySelector("select[name=lang]").value;
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.start();
    document.getElementById("recordStatus").classList.remove("hidden");

    recognition.onresult = function(event) {
        let transcript = event.results[0][0].transcript;
        document.querySelector("textarea[name=symptoms]").value = transcript;
    };

    recognition.onend = function() {
        document.getElementById("recordStatus").classList.add("hidden");
    };
}

function stopVoice() {
    if (recognition) recognition.stop();
}
