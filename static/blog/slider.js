document.addEventListener('DOMContentLoaded', () => {
    const slides = document.querySelectorAll('.hero-slide');
    const prevBtn = document.getElementById('prev-slide');
    const nextBtn = document.getElementById('next-slide');
    let current = 0;
    let interval;

    if (!slides.length) return;

    const showSlide = (index) => {
        slides.forEach(s => s.classList.remove('active'));
        slides[index].classList.add('active');
    };

    const nextSlide = () => {
        current = (current + 1) % slides.length;
        showSlide(current);
    };

    const prevSlide = () => {
        current = (current - 1 + slides.length) % slides.length;
        showSlide(current);
    };

    const startAuto = () => {
        interval = setInterval(nextSlide, 4000);
    };

    prevBtn.addEventListener('click', () => {
        clearInterval(interval);
        prevSlide();
        startAuto();
    });

    nextBtn.addEventListener('click', () => {
        clearInterval(interval);
        nextSlide();
        startAuto();
    });

    showSlide(0);
    startAuto();
});