const locationButton = document.getElementById(
    "detectLocation"
);

const message = document.getElementById(
    "locationMessage"
);

locationButton.addEventListener("click", () => {

    if (!navigator.geolocation) {

        message.textContent =
            "GPS location is not supported.";

        return;

    }

    locationButton.disabled = true;

    message.textContent =
        "Detecting your current location...";


    navigator.geolocation.getCurrentPosition(

        position => {

            document.getElementById("latitude").value =

                position.coords.latitude;


            document.getElementById("longitude").value =

                position.coords.longitude;


            document.getElementById("anchor").value = "";


            const accuracy = Math.round(
                position.coords.accuracy
            );


            message.textContent =

                `Location detected. Estimated accuracy: ±${accuracy} metres.`;


            if (accuracy > 200) {

                message.textContent +=

                    " Location precision is low. Use a mapped reference location or correct coordinates if needed.";

            }


            locationButton.disabled = false;

        },

        error => {

            message.textContent =

                "Location unavailable: " + error.message

                + " Select a mapped reference location instead.";

            locationButton.disabled = false;

        },

        {

            enableHighAccuracy: true,

            timeout: 20000,

            maximumAge: 0

        }

    );

});