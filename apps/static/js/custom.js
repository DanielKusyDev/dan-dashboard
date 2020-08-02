"use strict";
let successIziBody = {
    title: 'Success!',
    position: 'topRight',
};
let errorIziBody = {
    title: 'Error!',
    position: 'topRight',
    message: "Something went wrong. Try again later."
};
let warningIziBody = {
    title: 'Warning!',
    position: 'topRight'
};


$.fn.getLabels = function () {
    return this.map(function () {
        const labels = $(this).parents('label');
        if (this.id) {
            labels.add('label[for="' + this.id + '"]');
        }
        return labels.get();
    });
};

function getCookie(name) {
    var cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        var cookies = document.cookie.split(';');
        for (var i = 0; i < cookies.length; i++) {
            var cookie = cookies[i].trim();
            // Does this cookie string begin with the name we want?
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

var csrftoken = getCookie('csrftoken');

function csrfSafeMethod(method) {
    // these HTTP methods do not require CSRF protection
    return (/^(GET|HEAD|OPTIONS|TRACE)$/.test(method));
}

function check_if_selected_user_is_logged_user(selectedUserID) {
    const logged_user_is_the_selected_one = selectedUserID == loggedUserID;
    if (logged_user_is_the_selected_one) {
        iziToast.warning({
            title: "Warning!",
            position: 'topRight',
            message: "You can't select yourself."
        });
    }
    return logged_user_is_the_selected_one;
}

$.ajaxSetup({
    beforeSend: function (xhr, settings) {
        if (!csrfSafeMethod(settings.type) && !this.crossDomain) {
            xhr.setRequestHeader("X-CSRFToken", csrftoken);
        }
    }
});
$("#checkbox-all").prop("checked", false);
$(document).ready(function () {
    $("#id_mainCheckboxLabel").on("click", function () {
        const is_checked = $(this).parent().children("input").prop("checked");
        const datatableCheckboxInputs = document.querySelectorAll(".datatableCheckboxInput");
        datatableCheckboxInputs.forEach(e => {
            e.checked = !is_checked;
        });
    });
    if ($("div.actionsSelect").length != 0) {
        $("div.actionsSelect").html(`<select class="form-control form-control-sm select2">
                                    <option value="" disabled selected>Choose action for selected positions</option>
                                </select>`);
        const selectElement = $("div.actionsSelect select");
        selectElement.select2();

        $("div.executeAction").html(`<div class="btn btn-primary btn-sm" id="executeActionId">
                                    <span>
                                        <span>Execute</span>
                                    </span>
                                </div>`);
    }
});


$('.modal').on('shown.bs.modal', function (e) {
    $(this).resize();
})


const iziErrorXHR = (jqXHR) => {
    let body = errorIziBody;
    if (jqXHR.hasOwnProperty("responseJSON") && jqXHR.responseJSON.hasOwnProperty("error")) {
        let error = jqXHR.responseJSON.error;
        if (typeof error == "string") {
            body.message = error;
            iziToast.error(body);
        } else {
            jqXHR.responseJSON.error.forEach(e => {
                body.message = e;
                iziToast.error(body);
            });
        }
    } else {
        iziToast.error(body);
    }
}

const iziError = message => {
    iziToast.error({
        message: message,
        position: "topRight",
        title: "Error!"
    });
}

const iziSuccess = message => {
    iziToast.success({
        message: message,
        position: "topRight",
        title: "Success!"
    });
}


const iziWarning = message => {
    iziToast.warning({
        message: message,
        position: "topRight",
        title: "Warning!"
    });
}


function arrayRemove(arr, value) {
    return arr.filter(function (elem) {
        return elem != value;
    });
}

// function getVideoImage(path, callback) {
//     var me = this, video = document.createElement('video');
//     video.onloadedmetadata = function () {
//         const rand = Math.round(Math.random() * this.duration * 1000) + 1;
//         this.currentTime = rand / 1000;
//     };
//     video.onseeked = function (e) {
//         var canvas = document.createElement('canvas');
//         canvas.height = video.videoHeight;
//         canvas.width = video.videoWidth;
//         var ctx = canvas.getContext('2d');
//         ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
//         callback.call(me, canvas.toDataURL());
//     };
//     video.onerror = function (e) {
//         callback.call(me, undefined, undefined, e);
//     };
//     video.src = path;
// }