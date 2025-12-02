const socket = io();

// elements
const txt = document.getElementById('receivedText');
const copyTextBtn = document.getElementById('copyTextBtn');
const textSaved = document.getElementById('textSaved');
const receivedImage = document.getElementById('receivedImage');
const openImageBtn = document.getElementById('openImageBtn');
const imageSaved = document.getElementById('imageSaved');

socket.on('connect', () => {
  console.log('Connected to AirClip backend');
});

socket.on('pasted_text', data => {
  txt.value = data.text || '';
  textSaved.textContent = `Saved: ${data.path || '—'}`;
});

socket.on('pasted_image', data => {
  // data.data is a base64 image (jpeg) — show it
  receivedImage.src = 'data:image/jpeg;base64,' + data.data;
  imageSaved.textContent = `Saved: ${data.path || '—'}`;
});

copyTextBtn.addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(txt.value);
    textSaved.textContent = 'Copied to clipboard';
  } catch (e) {
    textSaved.textContent = 'Clipboard failed (browser permission)';
  }
});

openImageBtn.addEventListener('click', () => {
  // ask backend to open last saved image (backend will handle)
  socket.emit('open_last_image', {});
});
