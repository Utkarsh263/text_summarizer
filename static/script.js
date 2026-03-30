

document.getElementById("summarization-form").addEventListener("submit", async (e) => {
    e.preventDefault();

    const text = document.getElementById("dialogue-input").value.trim();
    const output = document.getElementById("summary-text");

    if (!text) return;

    output.innerText = "Processing...";

    try {
        const res = await fetch("http://127.0.0.1:8000/summarize/", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ dialogue: text })
        });

        const data = await res.json();
        output.innerText = data.summary;

    } catch (err) {
        output.innerText = "Error: " + err.message;
    }
});