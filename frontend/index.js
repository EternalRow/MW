let urlParams = new URLSearchParams(window.location.search);
const error = urlParams.get('error');
if (error) {
    const errorMessage = document.createElement('p');
    errorMessage.textContent = 'Nieprawidłowy login lub hasło.';
    errorMessage.style.color = 'red';
    errorMessage.style.marginBottom = 0;
    errorMessage.style.paddingBottom = 0;
    document.querySelector('#logo').appendChild(errorMessage);
};

async function sha256(text) {
  const bytes = new TextEncoder().encode(text);
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(digest))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
};

const API_URL = "/api/sesja";

document.querySelector('#logForm').addEventListener('submit', async function(event) {
    event.preventDefault();
    const login = document.querySelector('#username').value;
    const password = document.querySelector('#password').value;
    const hashedPassword = await sha256(password);
    const formData = new URLSearchParams();
    formData.append('username', login);
    formData.append('password', hashedPassword);

    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded'
            },
            body: formData
        });
        window.location.href = response.url;
    } catch (error) {
        console.error('Error:', error);
        window.location.href = 'http://localhost:8080?error=1';
    }
});