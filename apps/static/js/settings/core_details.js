$(document).on("change", ".custom-file-input", function (e) {
    const thisLabel = $(this).next("label");
    thisLabel.text($(this)[0].files[0].name);
    const hiddenInput = $(this).next("input[type=hidden]");
    console.log(hiddenInput)
    if(hiddenInput.length > 0)
        $(this).next("input[type=hidden]").val("");
});

$(document).on("click", ".clear_file_btn", function () {
    const input = $(this).parent().find("input[type=file]");
    input.val("");
    console.log($(this).next("input[type=hidden]"));
    $(this).next("input[type=hidden]").val("_clear");
    input.next(".custom-file-label").text("Choose file");
});