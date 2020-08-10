const galleryUrl = Urls["files:cms_api:images-list"]();
const deleteUrl = Urls["files:cms_api:images-delete_many"]();

const specificDropzoneOptions = {
    acceptedFiles: "image/jpeg,image/png",
    maxFiles: 50,
    parallelUploads: 50,
}