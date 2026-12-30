document.addEventListener("DOMContentLoaded", () => {

    const currentPath = window.location.pathname;

    document.querySelectorAll(

        ".booking-header nav a, " +

        ".app-sidebar a:not([data-view]), " +

        ".admin-sidebar a"

    ).forEach(link => {

        const target = new URL(

            link.href,

            window.location.origin

        );


        if (

            target.origin === window.location.origin

            && target.pathname === currentPath

            && !target.hash

        ) {

            link.setAttribute(

                "aria-current",

                "page"

            );

        }

    });

});