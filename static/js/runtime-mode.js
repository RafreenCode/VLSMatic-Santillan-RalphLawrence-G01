(() => {
  const node = document.getElementById('vlsmatic-runtime');
  if (!node) return;
  const mode = JSON.parse(node.textContent);
  console.log(
    `[VLSMatic] Requested: ${mode.requested_mode.toUpperCase()} | ` +
    `Active: ${mode.active_mode.toUpperCase()} | Database: ${mode.database}` +
    (mode.reason ? ` | Reason: ${mode.reason}` : ''),
  );
})();
