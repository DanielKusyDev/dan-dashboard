let massMailSending = false;

function getSelectOperations() {
    return {"1": sendMassEmail}
}

function getSendEmailAction() {
    return `<span data-toggle="tooltip" data-placement="top" data-delay='{"show":"300"}'
            data-original-title="Send email to the user"> 
                <div class="btn btn-sm btn-info actions mails" data-toggle="modal" data-target="#sendMailModal">
                    <i class="fas fa-envelope"></i>
                </div>
            </span>`
}

function getDeleteAction(elemId) {
    return `<span data-toggle="tooltip" data-placement="top" data-delay='{"show":"300"}' data-original-title="Delete user">
                <div class="btn btn-sm btn-danger delete-action actions" data-elem-id="${elemId}">
                    <i class="fas fa-trash-alt"></i>
                </div>
            </span>`
}

function getDetailsAction(profileUrl) {
    return `<span data-toggle="tooltip" data-placement="top" data-delay='{"show":"300"}'
                        data-original-title="Details">
                        <a href="${profileUrl}"><div class="btn btn-sm btn-primary actions"><i class="fas fa-eye"></i></div></a>
            </span>`
}

function getSuspensionAction() {
    return `<span data-toggle="tooltip" data-placement="top" data-delay='{"show":"300"}' data-original-title="Suspend">
                <div class="btn btn-sm btn-warning actions suspension"><i class="fas fa-lock"></i></div>
            </span>`
}

function getUnsuspensionAction() {
    return `<span data-toggle="tooltip" data-placement="left" data-delay='{"show":"300"}' data-original-title="Unsuspend">
                <div class="btn btn-sm btn-warning actions unsuspension"><i class="fas fa-lock-open"></i></div>
            </span>`
}


function getActionsColumnDefs() {
    return {
        targets: -1,
        width: "15%",
        render: function (e, a, t, n) {
            let profileUrl = Urls["users:details"]({"pk": t.id});
            let htmlContent = getDetailsAction(profileUrl);
            htmlContent += getSendEmailAction();
            if (t.is_suspended)
                htmlContent += getUnsuspensionAction();
            else
                htmlContent += getSuspensionAction();

            htmlContent += getDeleteAction(t.id);
            return `<div class="float-right" style="padding-right: 10px">${htmlContent}</div>`
        }
    }
}

const sendMassEmail = users_id => {
    massMailSending = true;
    $("#sendMailModal").modal("show");
};

const usersDatatableBasicConfig = {
    ...datatableServerSideSettings,
    columns: [
        {'data': "id", orderable: false, searchable: false, defaultContent: "-"},
        {'data': "username", orderable: true, searchable: true, defaultContent: "-"},
        {'data': "email", orderable: true, searchable: true, defaultContent: "-"},
        {'data': "id", orderable: true, searchable: true, defaultContent: "-"},
    ],
    order: [
        [1, "asc"]
    ],
    ajax: Urls['users:cms_api:users-list']() + "?format=datatables",
    createdRow: (row, data, index) => {
        $(row).data("elem-id", data.id);
        $(row).data("is_activated", data.is_activated);
    },
    columnDefs: [
        getDatatableCheckboxTarget("id_users_checkbox", 0),
        {
            targets: 0,
            width: "10%"
        },
        getActionsColumnDefs(),
    ],

};

window.usersDatatable = $('#main_users_table_id').DataTable({
        ...usersDatatableBasicConfig,
        ...dataTableExtraConfig()
    }
);

$(document).on('click', '#confirmDeletionButtonId', function () {
    $.ajax({
        async: false,
        url: Urls["users:cms_api:users-detail"]({"pk": selectedItemId}),
        type: "DELETE",
    }).done(function (data) {
        iziSuccess(data.message)
    }).fail(function (jqXHR) {
        iziErrorXHR(jqXHR)
    });
    $("#deleteModal").modal("hide");
    window.usersDatatable.ajax.reload();
});

$(document).on('click', '.unsuspension', function () {
    if ($(this).parent("td").parent("tr").data("is_activated")) {
        let url = Urls["users:cms_api:users-unsuspend"]({"pk": selectedItemId});
        url = url.replace("//", "/");
        $.ajax({
            url: url,
            type: "POST",
            async: false,
            success: (data, status, jqXHR) => {
                iziToast.success({
                    ...successIziBody,
                    message: data.message
                });
                window.usersDatatable.ajax.reload();
            },
            error: (jqXHR, status) => {
                iziErrorXHR(jqXHR);
            }
        });
    } else {
        iziToast.warning({
            ...errorIziBody,
            message: "Selected user has not yet activated his account."
        });
    }
});
$(document).on('click', '.suspension', function () {
    if (check_if_selected_user_is_logged_user(selectedItemId))
        return;
    let url = Urls["users:cms_api:users-suspend"]({"pk": selectedItemId});
    url = url.replace("//", "/");
    $.ajax({
        url: url,
        type: "DELETE",
        async: false,
        success: (data, status, jqXHR) => {
            iziToast.success({
                ...successIziBody,
                message: data.message
            });
            window.usersDatatable.ajax.reload();
        },
        error: (jqXHR, status) => {
            iziErrorXHR(jqXHR);
        }
    });
});
$(document).on("click", ".delete-action", function () {
    if (!check_if_selected_user_is_logged_user(selectedItemId))
        $("#deleteModal").modal("show");
});
$(document).on("click", "#sendMailButtonId", function (event) {
    let url = Urls["mails:mails-list"]();
    const me = $(this);
    let jsonToSend = {
        "to": selectedItems,
        "content": {
            "subject": $("#subject_id").val(),
            "body": $("#body_id").val(),
        }
    };

    $.ajax({
        type: "POST",
        url: url,
        data: JSON.stringify(jsonToSend),
        contentType: "application/json",
        cache: false,
        success: function (data) {
            iziToast.success({
                title: "Success!",
                message: data.message,
                position: "topRight"
            })
        },
        error: function (jqXHR, status) {
            iziErrorXHR(jqXHR);
        }
    });
    $("#sendMailModal").modal("hide");
    $("#checkbox-all").prop("checked", false);
});

$(document).on("submit", "#addUserFormId", function (event) {
    event.preventDefault();
    const url = Urls["users:cms_api:users-list"]();
    const jsonToSend = {
        "username": $("#id_username").val(),
        "email": $("#id_email").val()
    };
    $.ajax({
        type: "POST",
        url: url,
        data: JSON.stringify(jsonToSend),
        contentType: "application/json",
        cache: false,
        success: function (data) {
            iziToast.success({
                title: "Success!",
                message: data.message,
                position: "topRight"
            })
            window.usersDatatable.row.add({
                id: data.id,
                ...jsonToSend
            }).draw();
        },
        error: function (jqXHR, status) {
            iziErrorXHR(jqXHR);
        }
    });
    $("#addUserModal").modal("hide");
});
$(document).ready(function () {
    addOptionToActionsSelect("1", "Send emails");
});
