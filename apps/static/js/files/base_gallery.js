let selectionEnabled = false;
let selectedElements = [];
let currentPage = 1, totalPages = 10;
let successUpload = true;
const $pagination = $("#pagination");
const defaultPaginationOpts = {
    visiblePages: 5,
    first: `<i class="fas fa-chevron-left pagination-icons"></i><i class="fas fa-chevron-left pagination-icons"></i>`,
    prev: `<i class="fas fa-chevron-left"></i>`,
    next: `<i class="fas fa-chevron-right"></i>`,
    last: `<i class="fas fa-chevron-right pagination-icons"></i><i class="fas fa-chevron-right pagination-icons"></i>`,
    initiateStartPageClick: false,
    onPageClick: function (event, page) {
        currentPage = page;
        drawPage();
    }
};

Dropzone.options.uploadFileForm = {
    paramName: "file",
    maxFilesize: maxFileSize,
    autoProcessQueue: false,
    chunking: true,
    maxFiles: 30,
    parallelUploads: 30,
    chunkSize: 2000000 * 10,
    ...specificDropzoneOptions,
    sending: function (file, xhr, formData) {
        formData.append("name", file.name);
    },
    init: function () {
        this.on("complete", function (file) {
            successUpload &= file.status === "success";
            if (this.getUploadingFiles().length === 0 && this.getQueuedFiles().length === 0) {
                if (Dropzone.options.uploadFileForm.acceptedFiles.includes("video") && successUpload) {
                    iziSuccess("Video is being processed. It will appear on the list in a moment.")
                } else {
                    drawPage();
                }
            }
        });
        this.on("error", function (file, response) {
            $(file.previewElement).find('.dz-error-message').text(String(response.errors));
        });
    }
};

function removeFromSelected(elem, elem_id) {
    selectedElements = arrayRemove(selectedElements, elem_id);
    elem.children().fadeOut(300, function () {
        elem.removeClass("gallery-more");
    });
}

function clearSelected() {
    $(".gallery-item").each(function () {
        removeFromSelected($(this), $(this).data("elem_id"));
    });
}

function addToSelected(elem, elem_id) {
    selectedElements.push(elem_id);
    elem.children().fadeIn(300);
    elem.addClass("gallery-more");
}

function removeSelectedFromGallery() {
    selectedElements.forEach(e => {
        $(`.gallery-item[data-elem_id=${e}]`).closest("figure").fadeOut(100);
    });
    selectedElements = [];
    drawPage();
}

function drawPagination() {
    $pagination.twbsPagination('destroy');
    $pagination.twbsPagination({
        ...defaultPaginationOpts,
        startPage: currentPage,
        totalPages: totalPages
    });
}

function createGalleryItem(data) {
    let thumbnail;
    if (data.hasOwnProperty("thumbnail")) {
        thumbnail = data.thumbnail;
        if (!thumbnail)
            return null;
    } else {
        thumbnail = data.file;
    }

    const figure = $($("#galleryItemTemplateId").html());
    figure.attr("data-original-title", data.name);
    figure.find("figcaption").text(data.uploaded_at)

    const a = figure.find("a");
    a.attr("data-fancybox", "files");
    a.attr("href", data.file);
    a.attr("data-caption", `Uploaded <b>${data.user}</b> at ${data.uploaded_at}`);

    const img = a.children();
    img.attr("data-image", thumbnail);
    img.css("background-image", `url(${thumbnail})`);
    img.attr("data-elem_id", data.id);
    return figure;
}

function drawPage() {
    $(".gallery-lg").empty();
    $.ajax({
        url: galleryUrl,
        type: "GET",
        async: false
    }).done(function (data) {
        const galleryContainer = $(".gallery-lg");
        if (data.results.length != 0) {
            data.results.forEach(e => {
                const item = createGalleryItem(e);
                if (item != null)
                    galleryContainer.append(item);
            });
        } else {
            galleryContainer.closest(".card").css("background-color", "#fafafa");
            galleryContainer.append("<div style='text-align: center'>No data available.</div>")
        }
        if (data.results.length == data.count)
            totalPages = 1;
        else {
            totalPages = data.count / data.results.length;
            if (totalPages % 1 != 0)
                totalPages = parseInt(totalPages) + 1;
        }
        drawPagination();
    });
}

function preview(input) {
    const fileObj = input[0];
    if (fileObj) {
        const file = fileObj.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = function (e) {
                const parent = input.parent("div");
                parent.css("background-image", `url(${e.target.result})`);
                parent.css("background-size", `cover`);
                parent.css("background-position", `center center`);
            };
            reader.readAsDataURL(file);
        }
    }
}

$(document).on("click", "#confirmUpload", function (event) {
    Dropzone.forElement('#uploadFileForm').processQueue();
})

$(document).on("hidden.bs.modal", "#addFileModal", function () {
    Dropzone.forElement('#uploadFileForm').removeAllFiles(true);
});

$(document).on("click", "#selectForDeletionId", function () {
    const gallery_items = $(".gallery-item-a");
    let child = $(this).find(">:first-child");
    const x_icon = "fas fa-times";
    const thrash_icon = "fas fa-trash"
    const btn_after_enable = "btn-secondary";

    if (!selectionEnabled) {
        selectionEnabled = true;
        $("#afterSelectionButtons").css("display", "");
        gallery_items.removeAttr("data-fancybox");
        gallery_items.children().css("cursor", "default");

        $(this).removeClass("btn-danger").addClass(btn_after_enable);
        child.removeClass(thrash_icon).addClass(x_icon);
        child = child.next();
        child.text("Discard");
    } else {
        selectionEnabled = false;
        $("#afterSelectionButtons").css("display", "none");

        gallery_items.attr("data-fancybox", "files");
        gallery_items.children().css("cursor", "pointer");

        $(this).removeClass(btn_after_enable).addClass("btn-danger");
        $(this).next().children().remove();

        child.removeClass(x_icon).addClass(thrash_icon);
        child = child.next();
        child.text("Delete");

        clearSelected();
    }
    $(this).trigger("blur");
});

$(document).on("click", "#selectAllButton", function () {
    $(".gallery-item").each(function () {
        addToSelected($(this), $(this).data("elem_id"));
    });
});

$(document).on("click", ".gallery-item", function (e) {

    const thisElem = $(this);
    const thisElemId = thisElem.data("elem_id");
    if (selectionEnabled) {
        e.preventDefault();
        if (selectedElements.includes(thisElemId)) {
            removeFromSelected(thisElem, thisElemId);
        } else {
            addToSelected(thisElem, thisElemId);
        }
    }
});

$(document).on("click", "#confirmDeletionBtnId", function () {
    if (selectedElements.length === 0) {
        iziWarning("You must select some files to delete.")
    } else {
        $.ajax({
            url: deleteUrl,
            data: JSON.stringify(selectedElements),
            type: "DELETE",
            contentType: "application/json",
        }).fail(function (data) {
            iziError(data.error);
        }).done(function (data) {
            removeSelectedFromGallery();
            iziSuccess("Selected files were deleted.")
        });
    }
});

$(document).on("change", "#id_file", function () {
    const input = $(this);
    preview(input);
});

drawPage();
