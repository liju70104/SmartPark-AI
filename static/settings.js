
document.addEventListener("DOMContentLoaded", () => {

    const THEME_KEY = "smartpark-theme";

    const LANGUAGE_KEY = "smartpark-language";

    const theme = document.getElementById(
        "themePreference"
    );

    const language = document.getElementById(
        "languagePreference"
    );

    const button = document.getElementById(
        "savePreferences"
    );

    const message = document.getElementById(
        "settingsMessage"
    );


    try {

        theme.value =
            localStorage.getItem(THEME_KEY) === "light"
            ? "light"
            : "dark";

        language.value =
            localStorage.getItem(LANGUAGE_KEY) === "ta"
            ? "ta"
            : "en";

    } catch (error) {

        message.textContent =
            "Browser storage is unavailable.";

    }


    button.addEventListener("click", () => {

        try {

            localStorage.setItem(
                THEME_KEY,
                theme.value
            );

            localStorage.setItem(
                LANGUAGE_KEY,
                language.value
            );

            document.documentElement.dataset.spTheme =
                theme.value;

            message.textContent =
                "Preferences saved successfully.";

            setTimeout(() => {
                window.location.reload();
            }, 900);

        } catch (error) {

            message.textContent =
                "Unable to save browser preferences.";

        }

    });

});
