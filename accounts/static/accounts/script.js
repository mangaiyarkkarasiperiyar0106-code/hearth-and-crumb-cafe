function togglePassword(inputId) {
    var input = document.getElementById(inputId);
    if (input.type === "password") {
        input.type = "text";
    } else {
        input.type = "password";
    }
}

function validateLoginForm() {
    var username = document.getElementById("login-username").value.trim();
    var password = document.getElementById("login-password").value;

    if (username === "" || password === "") {
        alert("Please fill in both username and password.");
        return false;
    }
    return true;
}

function validateRegisterForm() {
    var password = document.getElementById("reg-password").value;
    var confirmPassword = document.getElementById("reg-confirm").value;

    if (password.length < 6) {
        alert("Password must be at least 6 characters long.");
        return false;
    }

    if (password !== confirmPassword) {
        alert("Passwords do not match.");
        return false;
    }
    return true;
}