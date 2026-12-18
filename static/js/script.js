
/* Intro Animation - Homepage Only */

const introScreen = document.getElementById("introScreen");

if (introScreen) {

    if (!sessionStorage.getItem("wanderlyIntroPlayed")) {

        const timeline = gsap.timeline({
            onComplete: () => {
                introScreen.style.display = "none";
                sessionStorage.setItem("wanderlyIntroPlayed", "true");
            }
        });

        timeline.to(".intro-logo", {
            opacity: 1,
            duration: 0.8,
            ease: "power2.out"
        });

        timeline.to(".intro-tagline", {
            opacity: 1,
            duration: 0.7
        }, "-=0.3");

        timeline.to(".intro-image", {
            height: 280,
            duration: 1,
            ease: "power3.inOut"
        });

        timeline.to(".intro-caption", {
            opacity: 1,
            duration: 0.6
        });

        timeline.to(introScreen, {
            opacity: 0,
            duration: 0.8,
            delay: 0.5,
            ease: "power2.inOut"
        });

    } else {
        introScreen.style.display = "none";
    }
}

/* Homepage Hero Animation */

if (document.querySelector(".hero")) {

    const heroTimeline = gsap.timeline();

    heroTimeline.from(".hero-tag", {
        opacity: 0,
        y: 20,
        duration: 0.7,
        ease: "power2.out"
    });

    heroTimeline.from(".hero h1", {
        opacity: 0,
        y: 35,
        duration: 1,
        ease: "power3.out"
    }, "-=0.3");

    heroTimeline.from(".hero-description", {
        opacity: 0,
        y: 20,
        duration: 0.7
    }, "-=0.5");

    heroTimeline.from(".hero-buttons", {
        opacity: 0,
        y: 20,
        duration: 0.7
    }, "-=0.4");

    heroTimeline.from(".hero-bottom", {
        opacity: 0,
        duration: 0.8
    }, "-=0.3");

    /* Slow Mountain Background Zoom */

    gsap.fromTo(".hero", {
        backgroundSize: "100% auto"
    }, {
        backgroundSize: "110% auto",
        duration: 12,
        ease: "none"
    });
}
/* Destination Discovery Form */

/* Destination Discovery Form */

const discoveryForm = document.getElementById("discoveryForm");

if (discoveryForm) {
    discoveryForm.addEventListener("submit", function () {

        const button = discoveryForm.querySelector(".discover-button");

        button.textContent = "Finding Destinations...";

        button.disabled = true;
    });
}
