
// # Author: Roopesh Kumar Reddy Kaipa
// # Date: 12/01/2025
console.log("JavaScript loaded!");

document.addEventListener('DOMContentLoaded', function() {
	const toggle = document.getElementById('mobileToggle');
	const mobileNav = document.getElementById('mobileNav');

	if (toggle && mobileNav) {
		toggle.addEventListener('click', function() {
			const isOpen = mobileNav.classList.toggle('open');
			mobileNav.classList.toggle('hidden', !isOpen);
			toggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
			mobileNav.setAttribute('aria-hidden', isOpen ? 'false' : 'true');
		});
	}
});