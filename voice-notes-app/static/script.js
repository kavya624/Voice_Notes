let recordBtn = document.getElementById('record');
let stopBtn = document.getElementById('stop');
let titleInput = document.getElementById('title');

let mediaRecorder;
let audioChunks = [];

recordBtn.onclick = async () => {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder = new MediaRecorder(stream);

    mediaRecorder.ondataavailable = (e) => {
        audioChunks.push(e.data);
    };

    mediaRecorder.onstop = async () => {
        const blob = new Blob(audioChunks, { type: 'audio/webm' });
        audioChunks = [];

        const formData = new FormData();
        formData.append('audio', blob);
        formData.append('title', titleInput.value || 'Untitled');

        await fetch('/upload', {
            method: 'POST',
            body: formData
        });

        location.reload(); // Show new note
    };

    mediaRecorder.start();
    recordBtn.disabled = true;
    stopBtn.disabled = false;
};

stopBtn.onclick = () => {
    mediaRecorder.stop();
    recordBtn.disabled = false;
    stopBtn.disabled = true;
};

function filterNotes() {
    const input = document.getElementById('search').value.toLowerCase();
    const items = document.querySelectorAll('.notes-list li');

    items.forEach(item => {
        const text = item.innerText.toLowerCase();
        item.style.display = text.includes(input) ? '' : 'none';
    });
}
