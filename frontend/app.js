let ws = null;
let isRunning = false;

// 📈 Graph variables
let chart = null;
let peopleData = [];
let labels = [];

// 🔊 SOUND CONTROL
let audioPlayed = false;
let prevPeople = 0;

function startSystem() {

    if (isRunning) {
        console.log("System already running");
        return;
    }

    const mode = document.getElementById("mode").value;
    const fileInput = document.getElementById("videoFile");

    ws = new WebSocket("ws://127.0.0.1:8000/ws");

    ws.onopen = function () {
        console.log("Connected to server");
        isRunning = true;

        updateStatus("● Monitoring...", "lime");

        // 📈 Init graph
        initChart();

        if (mode === "webcam") {
            ws.send(JSON.stringify({ mode: "webcam" }));
        }

        else if (mode === "video") {
            const file = fileInput.files[0];

            if (!file) {
                alert("Please upload a video file");
                stopSystem();
                return;
            }

            ws.send(JSON.stringify({ mode: "video" }));

            // 🔥 CHUNKED UPLOAD
            file.arrayBuffer().then(buffer => {

                const chunkSize = 64 * 1024;
                let offset = 0;

                function sendChunk() {
                    if (!ws || ws.readyState !== WebSocket.OPEN) return;

                    if (offset >= buffer.byteLength) {
                        console.log("✅ Video upload complete");
                        ws.send("END_VIDEO");
                        return;
                    }

                    const chunk = buffer.slice(offset, offset + chunkSize);
                    ws.send(chunk);
                    offset += chunkSize;

                    setTimeout(sendChunk, 10);
                }

                sendChunk();
            });
        }
    };

    ws.onmessage = function (event) {
        const data = JSON.parse(event.data);

        const people = data.people ?? 0;

        // 🔹 Dashboard
        document.getElementById("people").innerText = people;
        document.getElementById("risk").innerText = data.risk ?? "SAFE";
        document.getElementById("entry").innerText = data.entry_gate ?? "OPEN";
        document.getElementById("exit").innerText = data.exit_gate ?? "OPEN";

        if (data.area) {
            document.getElementById("area").innerText = data.area;
        }

        // 🎥 Video
        if (data.frame) {
            document.getElementById("video").src =
                "data:image/jpeg;base64," + data.frame;
        }

        // 🔊 SOUND + ALERT LOGIC
        const alertBox = document.getElementById("alertBox");
        const alertSound = document.getElementById("alertSound");

        const diff = people - prevPeople;
        prevPeople = people;

        if (data.risk === "CRITICAL") {

            alertBox.innerHTML = "🚨 EVACUATE IMMEDIATELY!";
            alertBox.style.color = "red";

            if (!audioPlayed) {
                alertSound.play().catch(()=>{});
                audioPlayed = true;
            }

        } 
        else if (diff >= 5) {   // 🔥 CROWD INCREASE

            alertBox.innerHTML = "📈 Crowd Increasing Rapidly!";
            alertBox.style.color = "yellow";

            if (!audioPlayed) {
                alertSound.play().catch(()=>{});
                audioPlayed = true;
            }

        }
        else if (data.risk === "WARNING") {

            alertBox.innerHTML = "⚠️ Crowd Increasing!";
            alertBox.style.color = "orange";

            if (!audioPlayed) {
                alertSound.play().catch(()=>{});
                audioPlayed = true;
            }

        } 
        else {

            alertBox.innerHTML = "✅ Safe";
            alertBox.style.color = "lightgreen";

            // 🔄 Reset sound trigger
            audioPlayed = false;
        }

        // 📈 Graph update
        updateGraph(people);
    };

    ws.onerror = function (error) {
        console.error("WebSocket error:", error);
    };

    ws.onclose = function () {
        console.log("Connection closed");
        isRunning = false;
        updateStatus("● Stopped", "gray");
    };
}


// 🔴 STOP
function stopSystem() {
    if (ws) {
        try {
            if (ws.readyState === WebSocket.OPEN) {
                ws.send("STOP");
            }
        } catch (e) {}

        ws.close();
        ws = null;
    }

    isRunning = false;

    document.getElementById("video").src = "";
    document.getElementById("people").innerText = "0";
    document.getElementById("risk").innerText = "SAFE";
    document.getElementById("entry").innerText = "OPEN";
    document.getElementById("exit").innerText = "OPEN";
    document.getElementById("area").innerText = "-";
    document.getElementById("alertBox").innerHTML = "";

    updateStatus("● System Idle", "lightgreen");

    if (chart) {
        chart.destroy();
        chart = null;
    }
    peopleData = [];
    labels = [];
    prevPeople = 0;
    audioPlayed = false;

    console.log("🛑 System stopped");
}


// 🔹 STATUS
function updateStatus(text, color) {
    const status = document.getElementById("status");
    if (status) {
        status.innerText = text;
        status.style.color = color;
    }
}


// ============================
// 📈 GRAPH
// ============================

function initChart() {

    const ctx = document.getElementById("crowdChart").getContext("2d");

    chart = new Chart(ctx, {
        type: "line",
        data: {
            labels: labels,
            datasets: [{
                label: "People Count",
                data: peopleData,
                borderWidth: 2,
                fill: false,
                tension: 0.3
            }]
        },
        options: {
            responsive: true,
            animation: false,
            scales: {
                x: {
                    title: { display: true, text: "Time" }
                },
                y: {
                    title: { display: true, text: "People" },
                    beginAtZero: true
                }
            }
        }
    });
}


function updateGraph(people) {

    if (!chart) return;

    const now = new Date().toLocaleTimeString();

    labels.push(now);
    peopleData.push(people);

    if (labels.length > 20) {
        labels.shift();
        peopleData.shift();
    }

    chart.update();
}