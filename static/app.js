// Эффект печатной машинки для hero-текста
const phrases = [
    "Python-разработчик",
    "Исследователь данных",
    "Создатель блогов"
];
let phraseIndex = 0;
let charIndex = 0;
let isDeleting = false;

const typewriterElement = document.getElementById('typewriter');
const typewriterCursor = document.querySelector('.typewriter-cursor');

if (typewriterElement) {
    const typeSpeed = 80;
    const deleteSpeed = 40;
    const pauseEnd = 2000;
    const pauseStart = 500;

    function type() {
        if (!typewriterElement) return;
        const currentPhrase = phrases[phraseIndex];
        if (isDeleting) {
            typewriterElement.textContent = currentPhrase.substring(0, charIndex - 1);
            charIndex--;
        } else {
            typewriterElement.textContent = currentPhrase.substring(0, charIndex + 1);
            charIndex++;
        }

        let delay = isDeleting ? deleteSpeed : typeSpeed;

        if (!isDeleting && charIndex === currentPhrase.length) {
            delay = pauseEnd;
            isDeleting = true;
        } else if (isDeleting && charIndex === 0) {
            isDeleting = false;
            phraseIndex = (phraseIndex + 1) % phrases.length;
            delay = pauseStart;
        }
        setTimeout(type, delay);
    }

    document.addEventListener('DOMContentLoaded', () => setTimeout(type, 500));
}

// Плавная прокрутка для якорей
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({ behavior: 'smooth' });
        }
    });
});