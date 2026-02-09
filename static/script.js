function addScore() {
    const data = {
        student_id: document.getElementById("student_id").value,
        name: document.getElementById("name").value,
        subject: document.getElementById("subject").value,
        score: document.getElementById("score").value
    };

    fetch("/add_score", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data)
    })
    .then(res => res.json())
    .then(res => {
        document.getElementById("msg").innerText = res.message;
        loadBlocks();
    });
}

function loadBlocks() {
    fetch("/blocks")
        .then(res => res.json())
        .then(data => {
            let html = "";
            data.forEach(block => {
                if (block.index === 0) return;
                html += `
                    <tr>
                        <td>${block.index}</td>
                        <td>${block.data.name}</td>
                        <td>${block.data.subject}</td>
                        <td>${block.data.score}</td>
                        <td>${block.hash.substring(0,14)}...</td>
                    </tr>
                `;
            });
            document.getElementById("blockTable").innerHTML = html;
        });
}

loadBlocks();
