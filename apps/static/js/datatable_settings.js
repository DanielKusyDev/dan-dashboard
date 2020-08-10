let selectedItems, selectedItemId;
const datatableServerSideSettings = {
    lengthMenu: [10, 25, 50, 75, 100],
    responsive: true,
    processing: true,
    language: {
        'loadingRecords': '&nbsp;',
    }
};

function getDatatableCheckboxTarget(id, targets = 0, width = "10%") {
    return {
        targets: targets,
        className: "text-center",
        width: width,
        render: function (e, a, t, n) {
            const fullId = id + "-" + t.id;
            return `<div class="custom-checkbox custom-control">
                        <input type="checkbox" data-checkboxes="mygroup" data-checkbox-role="dad" data-elem-id="${t.id}"
                         class="datatableCheckboxInput custom-control-input" id="${fullId}">
                        <label for="${fullId}" class="custom-control-label datatableCheckboxLabel">&nbsp;</label>
                      </div>`;
        }
    };
}

function dataTableExtraConfig() {
    return {
        dom: "<'row'<'col-sm-6 col-md-3 actionsSelect'><'col-sm-3 col-md-3 executeAction'><'col-sm-3 offset-md-3 col-md-3'f>>" +
            "<'row'<'col-sm-12'tr>>" +
            "<'row'<'col-sm-12 col-md-5'l><'col-sm-12 col-md-7'p>>",
    };
}

function addOptionToActionsSelect(value, text, attrs) {
    const data = {
        id: value,
        text: text
    };
    const newOption = new Option(data.text, data.id, false, false);
    $('div.actionsSelect select').append(newOption).trigger('change');
    return newOption;
}

function getSelectOperations() {
    throw Error();
}

$(document).on("click", "#executeActionId", function () {
    const checked_checkboxes = $(".datatableCheckboxInput:checked");
    selectedItems = [];
    checked_checkboxes.each((i, elem) => {
        selectedItems.push($(elem).data("elem-id"));
    });
    const selectElement = $("div.actionsSelect select");
    const optionsOperationsMapping = getSelectOperations();

    if (selectElement.val() == null) {
        iziToast.warning({
            ...warningIziBody,
            "message": "You must select action to perform."
        });
        return;
    }
    else if (checked_checkboxes.length <= 0) {
        iziToast.warning({
            ...warningIziBody,
            "message": "You must select at least one item to proceed."
        });
    } else {
        optionsOperationsMapping[selectElement.val()](selectedItems);
    }
    selectElement.val(null).trigger('change');
})

$(document).on("click", ".actions", function () {
    selectedItems = [];
    selectedItemId = $(this).closest("tr").data("elem-id");
    selectedItems.push(selectedItemId);
});