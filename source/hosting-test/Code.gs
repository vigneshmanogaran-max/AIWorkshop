/**
 * AI Workshop Lab: hosting test.
 * A throwaway web app that checks whether everything the lab needs works
 * inside an Apps Script page. Delete the project after the test.
 */
function doGet() {
  return HtmlService.createHtmlOutputFromFile('Test')
    .setTitle('Lab hosting test')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1');
}

/** Who is signed in, as the server sees it. */
function whoAmI() {
  return {
    activeUser: Session.getActiveUser().getEmail(),
    effectiveUser: Session.getEffectiveUser().getEmail(),
    serverTime: new Date().toISOString()
  };
}
