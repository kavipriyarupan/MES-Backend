const websocket = new WebSocket('ws://localhost:8000/ws/live-data/');

websocket.onopen = function(event) {
    console.log("✅ WebSocket connection established.");
};

websocket.onmessage = function(event) {
    console.log("Received data:", event.data);  // Log received data
    const liveData = JSON.parse(event.data);
    document.getElementById('live-data').innerText = 
        `Tag1: ${liveData.tag1}, Tag2: ${liveData.tag2}`;
};

websocket.onerror = function(error) {
    console.error("WebSocket error:", error);
};

websocket.onclose = function() {
    console.log("WebSocket connection closed.");
};