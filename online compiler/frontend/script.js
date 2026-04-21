async function runCode() {
    const output = document.getElementById("output");

    const code = document.getElementById("code").value;
    const language = document.getElementById("language").value;

    output.innerText = "Running...";

    try {
        const response = await fetch("http://127.0.0.1:5000/run", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                code: code,
                language: language
            })
        });

        const data = await response.json();

        if (data.error) {
            output.innerText = "Error:\n" + data.error;
        } else {
            output.innerText = data.output || "No output";
        }

    } catch (err) {
        output.innerText = "Backend not reachable";
    }
}