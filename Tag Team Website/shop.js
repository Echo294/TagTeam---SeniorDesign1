
document.addEventListener("DOMContentLoaded", async () => {

    const diamondBalance =
        document.getElementById("diamondBalance");

    const shopMessage =
        document.getElementById("shopMessage");

    const purchaseButtons =
        document.querySelectorAll("[data-package]");

    function showMessage(text, type = "info") {
        shopMessage.textContent = text;
        shopMessage.className = type;
    }

    function setButtonsDisabled(disabled) {
        purchaseButtons.forEach(button => {
            button.disabled = disabled;
        });
    }

    async function loadBalance() {

        const response = await fetch("/api/me", {
            cache: "no-store"
        });

        if (response.status === 401) {
            window.location.href = "login.html";
            return false;
        }

        if (!response.ok) {
            throw new Error("Unable to load account.");
        }

        const player = await response.json();

        diamondBalance.textContent =
            Number(player.premium_currency).toLocaleString();

        return true;
    }

    try {

        const loggedIn = await loadBalance();

        if (!loggedIn) return;

        setButtonsDisabled(false);

    } catch (error) {

        showMessage(error.message, "error");

        return;
    }

    const params = new URLSearchParams(
        window.location.search
    );

    const payment = params.get("payment");

    if (payment === "success") {

        showMessage(
            "Checkout completed. Waiting for payment confirmation.",
            "info"
        );

        // Refresh balance while the webhook is processed.

        let attempts = 0;

        const refreshTimer = setInterval(async () => {

            attempts++;

            try {
                await loadBalance();
            } catch (error) {
                console.error(error);
            }

            if (attempts >= 10) {

                clearInterval(refreshTimer);

                showMessage(
                    "Balance refreshed. If diamonds are missing, check again shortly.",
                    "info"
                );
            }

        }, 2000);

    } else if (payment === "cancelled") {

        showMessage(
            "Payment cancelled. No diamonds were purchased.",
            "info"
        );
    }

    if (payment) {

        window.history.replaceState(
            {},
            document.title,
            window.location.pathname
        );
    }

    purchaseButtons.forEach(button => {

        button.addEventListener("click", async () => {

            const packageId = button.dataset.package;

            setButtonsDisabled(true);

            button.textContent = "Loading...";

            showMessage(
                "Connecting to secure Stripe checkout..."
            );

            try {

                const response = await fetch(
                    "/api/create-checkout-session",
                    {
                        method: "POST",

                        headers: {
                            "Content-Type": "application/json"
                        },

                        body: JSON.stringify({
                            package: packageId
                        })
                    }
                );

                const data = await response.json();

                if (!response.ok) {

                    throw new Error(
                        data.error || "Checkout failed."
                    );
                }

                window.location.href = data.url;

            } catch (error) {

                showMessage(error.message, "error");

                setButtonsDisabled(false);

                button.textContent = "Buy Now";
            }

        });

    });

});
