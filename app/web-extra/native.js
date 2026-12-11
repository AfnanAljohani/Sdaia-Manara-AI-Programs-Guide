// Manara inside the iOS app: small bridges from the web page to iOS through Capacitor.
// The website never loads this file; it is added only to the app's bundled copy (see scripts/prepare-web.mjs).
(function () {
  var C = window.Capacitor;
  if (!C || !C.isNativePlatform || !C.isNativePlatform()) return;
  var P = C.Plugins || {};
  document.documentElement.classList.add('native-app');

  // Native share sheet for the "share" buttons
  if (P.Share) {
    navigator.share = function (d) { return P.Share.share({ title: d.title || 'منارة', text: d.text || '', url: d.url || undefined, dialogTitle: d.title || 'منارة' }); };
  }

  // Light haptic feedback on sending a message and saving to the plan
  function tap() { if (P.Haptics) P.Haptics.impact({ style: 'LIGHT' }).catch(function () {}); }
  document.addEventListener('submit', tap, true);
  document.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('[data-add],[data-a=plan],#wizSave,[data-remind]')) tap(); }, true);

  // "Remind me to check in 2 weeks": a local notification, scheduled only after the person allows notifications
  window.ManaraNative = {
    remind: function (r) {
      var N = P.LocalNotifications;
      if (!N) return Promise.resolve(false);
      return N.requestPermissions().then(function (p) {
        if (p.display !== 'granted') return false;
        var id = Math.abs(Array.from(r.id).reduce(function (h, ch) { return (h * 31 + ch.charCodeAt(0)) | 0; }, 7)) % 2000000000;
        return N.schedule({ notifications: [{ id: id, title: r.title, body: r.body, schedule: { at: new Date(Date.now() + r.days * 864e5) }, extra: { program: r.id } }] }).then(function () { return true; });
      });
    },
  };

  // Tapping a reminder opens the radar
  if (P.LocalNotifications) {
    P.LocalNotifications.addListener('localNotificationActionPerformed', function () {
      var t = document.getElementById('t-radar'); if (t) { t.click(); document.getElementById('try').scrollIntoView(); }
    });
  }
  window.addEventListener('load', function () {
    if (P.StatusBar) P.StatusBar.setStyle({ style: 'DARK' }).catch(function () {});
    if (P.SplashScreen) P.SplashScreen.hide().catch(function () {});
  });
})();
