mergeInto(LibraryManager.library, {
  MBExit: function () {
    try { window.parent.postMessage({ type: 'mb-exit' }, '*'); } catch (e) {}
  }
});
