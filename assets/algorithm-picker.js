(function () {
    "use strict";

    // The picker opens on hover/focus with CSS only. After a choice the pointer
    // is still over the list, so mark the picker as closed until the pointer
    // (or keyboard focus) leaves it, which lets the CSS open rule apply again.
    document.addEventListener("click", function (event) {
        var target = event.target;
        if (!target || !target.closest) {
            return;
        }
        var option = target.closest(
            "#algorithm-select .dash-options-list-option"
        );
        if (!option) {
            return;
        }
        var picker = option.closest(".algorithm-select");
        if (picker) {
            picker.setAttribute("data-closed", "");
        }
    });

    // Re-open on the next hover inside the picker. The click above runs last,
    // so the selection itself does not clear the flag.
    document.addEventListener("mouseover", function (event) {
        var target = event.target;
        if (!target || !target.closest) {
            return;
        }
        var picker = target.closest(".algorithm-select");
        if (picker) {
            picker.removeAttribute("data-closed");
        }
    });

    document.addEventListener("mouseout", function (event) {
        var target = event.target;
        if (!target || !target.closest) {
            return;
        }
        var picker = target.closest(".algorithm-select");
        if (!picker) {
            return;
        }
        if (event.relatedTarget && picker.contains(event.relatedTarget)) {
            return;
        }
        picker.removeAttribute("data-closed");
    });

    document.addEventListener("focusout", function (event) {
        var target = event.target;
        if (!target || !target.closest) {
            return;
        }
        var picker = target.closest(".algorithm-select");
        if (!picker) {
            return;
        }
        if (event.relatedTarget && picker.contains(event.relatedTarget)) {
            return;
        }
        picker.removeAttribute("data-closed");
    });
})();
