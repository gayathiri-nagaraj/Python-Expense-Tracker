
document.addEventListener("DOMContentLoaded", function () {

    console.log("Expense Tracker loaded successfully!");

    const amountInput = document.querySelector(
        'input[name="amount"]'
    );

    const expenseForm = document.querySelector("form");

    expenseForm.addEventListener("submit", function (event) {

        const amount = parseFloat(amountInput.value);

        if (isNaN(amount) || amount <= 0) {
            event.preventDefault();
            alert("Please enter a valid expense amount.");
        }

    });

});
