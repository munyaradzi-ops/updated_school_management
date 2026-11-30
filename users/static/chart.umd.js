(function (root, factory) {
  if (typeof define === "function" && define.amd) {
    define([], factory);
  } else if (typeof exports === "object") {
    module.exports = factory();
  } else {
    root.Chartist = factory();
  }
})(this, function () {
  var Chartist = { version: "0.11.4" };

  Chartist.Bar = function (query, data, options) {
    var el = document.querySelector(query);
    if (!el) return;
    var labels = data.labels,
      values = data.series[0];
    var html =
      '<div style="display:flex; align-items:flex-end; justify-content:space-around; height:200px; padding-top:20px; border-bottom:2px solid #e2e8f0;">';
    for (var i = 0; i < values.length; i++) {
      var pct = values[i] * 15; // Scaled height parameter representation
      html +=
        '<div style="display:flex; flex-direction:column; align-items:center; width:40px;">' +
        '<span style="font-size:10px; font-weight:bold; margin-bottom:4px; color:#4f46e5;">' +
        values[i] +
        "</span>" +
        '<div style="height:' +
        Math.max(pct, 10) +
        'px; width:100%; bg-color:#4f46e5; border-radius:4px 4px 0 0;" class="bg-indigo-600"></div>' +
        '<span style="font-size:10px; color:#64748b; margin-top:8px; white-space:nowrap;">' +
        labels[i] +
        "</span>" +
        "</div>";
    }
    html += "</div>";
    el.innerHTML = html;
  };

  Chartist.Pie = function (query, data, options) {
    var el = document.querySelector(query);
    if (!el) return;
    var paid = data.series[0],
      owed = data.series[1];
    var total = paid + owed;
    if (total === 0) {
      paid = 0;
      owed = 1;
      total = 1;
    }
    var paidPct = Math.round((paid / total) * 100);
    var owedPct = Math.round((owed / total) * 100);

    el.innerHTML =
      '<div style="display:flex; flex-direction:column; align-items:center; justify-content:center; height:200px;">' +
      '<div style="display:flex; gap:16px; margin-bottom:20px; font-size:13px; font-weight:bold;">' +
      '<span style="color:#10b981;">🟢 Paid: ' +
      paidPct +
      "% ($" +
      paid +
      ")</span>" +
      '<span style="color:#ef4444;">🔴 Owed: ' +
      owedPct +
      "% ($" +
      owed +
      ")</span>" +
      "</div>" +
      '<div style="width:100%; bg-color:#f1f5f9; height:24px; border-radius:12px; overflow:hidden; display:flex;" class="bg-slate-100">' +
      (paid > 0
        ? '<div style="width:' +
          paidPct +
          '%; bg-color:#10b981;" class="bg-emerald-500"></div>'
        : "") +
      (owed > 0
        ? '<div style="width:' +
          owedPct +
          '%; bg-color:#ef4444;" class="bg-rose-500"></div>'
        : "") +
      "</div>" +
      "</div>";
  };

  return Chartist;
});
