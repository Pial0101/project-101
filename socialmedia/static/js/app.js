// Polls every 10 seconds to check for new notifications
setInterval(async () => {
  try {
    const res = await fetch('/api/notifications');
    const notifications = await res.json();

    if (notifications.length > 0) {
      showToast(`🔔 You have ${notifications.length} new notifications`);
    }
  } catch (err) {
    console.error('Error fetching notifications:', err);
  }
}, 10000);

// Toast popup function
function showToast(msg) {
  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.textContent = msg;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 4000);
}
function startVoiceInput() {
  const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
  recognition.lang = 'en-US';

  recognition.onresult = (e) => {
    document.getElementById('jobSearchVoice').value = e.results[0][0].transcript;
  };

  recognition.onerror = (e) => {
    alert('Voice recognition error: ' + e.error);
  };

  recognition.start();
}
