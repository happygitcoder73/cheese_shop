document.addEventListener('DOMContentLoaded', function() {
    // Auto-hide messages after 5 seconds
    const messages = document.querySelectorAll('.alert');
    messages.forEach(function(message) {
        setTimeout(function() {
            message.style.opacity = '0';
            setTimeout(function() {
                message.remove();
            }, 500);
        }, 5000);
    });

    // Phone number formatting
    const phoneInput = document.querySelector('input[name="phone"]');
    if (phoneInput) {
        phoneInput.addEventListener('input', function(e) {
            let value = e.target.value.replace(/\D/g, '');
            if (value.length > 0) {
                if (value.startsWith('7') || value.startsWith('8')) {
                    if (value.startsWith('8')) {
                        value = '7' + value.substring(1);
                    }
                    if (value.length > 1) {
                        value = '+7 (' + value.substring(1, 4);
                    }
                    if (value.length > 7) {
                        value = value + ') ' + value.substring(7, 10);
                    }
                    if (value.length > 12) {
                        value = value + '-' + value.substring(12, 14);
                    }
                    if (value.length > 15) {
                        value = value + '-' + value.substring(15, 17);
                    }
                }
            }
            e.target.value = value;
        });
    }
});