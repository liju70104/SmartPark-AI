(() => {

    function isDarkSurface(element) {

        const style = getComputedStyle(element);

        const values = [

            style.backgroundColor,

            style.backgroundImage

        ].join(" ");


        const matches = values.matchAll(
            /rgba?\(([^)]+)\)/g
        );


        const colors = [];


        for (const match of matches) {

            const numbers = match[1]
                .match(/[\d.]+/g)
                ?.map(Number);


            if (!numbers || numbers.length < 3) {

                continue;

            }


            if (numbers.length === 4 &&
                numbers[3] < 0.5) {

                continue;

            }


            const brightness =

                numbers[0] * 0.299 +

                numbers[1] * 0.587 +

                numbers[2] * 0.114;


            colors.push(brightness);

        }


        return colors.length > 0 &&

            colors.every(brightness =>
                brightness < 120
            );

    }



    function fixContrast() {

        if (

            document.documentElement.dataset.spTheme

            !== "light"

        ) {

            return;

        }


        const headings = document.querySelectorAll(

            "h1, h2, h3, h4, .chart-title, .analytics-title"

        );


        headings.forEach(heading => {

            if (heading.closest(

                ".leaflet-container, nav, aside, .sidebar"

            )) {

                return;

            }


            let panel = heading.parentElement;


            for (let level = 0; level < 6; level++) {

                if (

                    !panel ||

                    panel === document.body ||

                    panel === document.documentElement

                ) {

                    break;

                }


                if (

                    panel.classList.contains(
                        "sp-light-contrast-panel"
                    )

                ) {

                    break;

                }


                if (isDarkSurface(panel)) {

                    panel.classList.add(

                        "sp-light-contrast-panel"

                    );

                    break;

                }


                panel = panel.parentElement;

            }

        });

    }



    function initialize() {

        fixContrast();


        new MutationObserver(fixContrast).observe(

            document.documentElement,

            {

                attributes: true,

                attributeFilter: ["data-sp-theme"]

            }

        );


        let pending = false;


        new MutationObserver(records => {

            // Text-only timer updates and menu-control rerenders do not add headings.
            const headingSelector = "h1, h2, h3, h4, .chart-title, .analytics-title";
            if (!records.some(record => [...record.addedNodes].some(node =>
                node.nodeType === Node.ELEMENT_NODE &&
                (node.matches(headingSelector) || node.querySelector(headingSelector))
            ))) return;

            if (

                pending ||

                document.documentElement.dataset.spTheme
                    !== "light"

            ) {

                return;

            }


            pending = true;


            requestAnimationFrame(() => {

                pending = false;

                fixContrast();

            });

        }).observe(document.body, {

            childList: true,

            subtree: true

        });

    }


    if (document.readyState === "loading") {

        document.addEventListener(

            "DOMContentLoaded",

            initialize

        );

    } else {

        initialize();

    }

})();
