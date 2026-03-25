{% extends "base.html" %}
{% block content %}

<div class="card farmer">
    <h2 id="title">👨‍🌾 Farmer Dashboard</h2>

    <select id="langSelect" onchange="changeLang()">
        <option value="en">English</option>
        <option value="te">తెలుగు</option>
        <option value="hi">हिंदी</option>
    </select>

    <p id="infoText">
        🎙️ Speak symptoms or type below
    </p>

    <div id="recordStatus" class="record-status hidden">
        🎙️ Recording...
    </div>

    <form method="POST" action="/predict" enctype="multipart/form-data">

        <textarea id="symptoms" name="symptoms"
        placeholder="Symptoms will appear here..."
        required></textarea>

        <input type="file" name="image" accept="image/*">

        <input type="hidden" id="lat" name="lat">
        <input type="hidden" id="lon" name="lon">

        <div class="button-group">
            <button type="button" class="btn gps" onclick="getLocation()" id="gpsBtn">
                📍 Get Location
            </button>

            <button type="button" class="btn voice" onclick="startVoice()" id="voiceBtn">
                🎤 Start Recording
            </button>

            <button type="button" class="btn stop" onclick="stopVoice()" id="stopBtn">
                ⏹ Stop
            </button>

            <button type="submit" class="btn predict" id="predictBtn">
                🔍 Predict Disease
            </button>
        </div>
    </form>
</div>

<script src="/static/gps.js"></script>
<script src="/static/voice.js"></script>
<script src="/static/lang.js"></script>

{% endblock %}
