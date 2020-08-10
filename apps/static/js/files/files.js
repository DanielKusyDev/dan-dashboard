const deleteFiles = () => {
    $("#deleteModal").modal("show");
}

function getSelectOperations() {
    return {"1": deleteFiles}
}

function getDeleteAction(elemId) {
    return `<span data-toggle="tooltip" data-placement="top" data-delay='{"show":"300"}' data-original-title="Delete file">
                <div class="btn btn-sm btn-danger delete-action actions" data-elem-id="${elemId}">
                    <i class="fas fa-trash-alt"></i>
                </div>
            </span>`
}

function getDownloadAction(file, filename) {
    return `<span data-toggle="tooltip" data-placement="top" data-delay='{"show":"300"}' data-original-title="Download">
            <div data-href="${file}" data-name="${filename}" class="btn btn-primary download-action btn-sm actions">
                <i class="fas fa-download"></i>
            </div>
        </span>`
}

const actions = (e, a, t, n) => {
    let actions = getDownloadAction(t.file, t.name);
    actions += getDeleteAction(t.id);
    return actions;
}

window.mainDatatable = $("#mainTableId").DataTable({
    ...datatableServerSideSettings,
    ajax: Urls['files:cms_api:files-list']() + "?format=datatables",
    createdRow: (row, data, index) => {
        $(row).data("elem-id", data.id);
    },
    order: [
        [1, "asc"]
    ],
    iDisplayLength: 25,
    columns: [
        {'data': "id", orderable: false, searchable: false, defaultContent: "-"},
        {'data': "name", orderable: true, searchable: true, defaultContent: "-"},
        {'data': "size", orderable: true, searchable: true, defaultContent: "-"},
        {'data': "uploaded_at", orderable: true, searchable: true, defaultContent: "-"},
        {'data': "user", orderable: true, searchable: true, defaultContent: "-"},
    ],
    columnDefs: [
        getDatatableCheckboxTarget("id_files_checkbox", 0),
        {
            targets: 3,
            width: "10%"
        },
        {
            targets: 2,
            width: "10%",
            render: (e, a, t, n) => {
                // convert to kB
                let size = t.size / 1000;
                let unit = "kB";
                if (Math.round(size) >= 1000) {
                    size /= 1000;
                    unit = "MB";
                }

                return `${Math.round(size)} ${unit}`
            }
        },
        {
            targets: 5,
            width: "10%",
            render: actions
        }
    ],
    ...dataTableExtraConfig()
});


Dropzone.options.uploadFileForm = {
    paramName: "file",
    maxFilesize: maxFileSize,
    autoProcessQueue: false,
    maxFiles: 30,
    parallelUploads: 30,
    sending: function (file, xhr, formData) {
        formData.append("name", file.name);
    },
    init: function () {
        this.on("complete", function (file) {
            if (this.getUploadingFiles().length === 0 && this.getQueuedFiles().length === 0) {
                window.mainDatatable.ajax.reload();
            }
        });
        this.on("error", function (file, response) {
            $(file.previewElement).find('.dz-error-message').text(String(response.errors));
        });
    }
};

$(document).on("click", "#confirmUploadId", function (event) {
    Dropzone.forElement('#uploadFileForm').processQueue();
})

$(document).on("hidden.bs.modal", "#uploadFileModal", function () {
    Dropzone.forElement('#uploadFileForm').removeAllFiles(true);
});

$(document).on("click", ".delete-action", function (event) {
    $("#deleteModal").modal("show");
});
$(document).on('click', '#confirmDeletionButtonId', function () {
    $.ajax({
        async: false,
        url: Urls["files:cms_api:files-delete_many"](),
        data: JSON.stringify(selectedItems),
        contentType: "application/json",
        type: "DELETE",
    }).done(function (data) {
        iziSuccess("Items were deleted.");
    }).fail(function (jqXHR) {
        iziErrorXHR(jqXHR)
    });
    $("#checkbox-all").prop("checked", false);
    $("#deleteModal").modal("hide");
    window.mainDatatable.ajax.reload();
});

$(document).on("click", ".download-action", function (e) {
    e.preventDefault();
    let url = $(this).data("href");
    const filename = $(this).data("name");
    fetch(url)
        .then(resp => resp.blob())
        .then(blob => {
            url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.style.display = 'none';
            a.href = url;
            // the filename you want
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
        })
});

$(document).ready(function () {
    addOptionToActionsSelect("1", "Delete files");
});