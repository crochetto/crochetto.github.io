/* Settings you may change. Nothing in this file is secret: Firebase web keys are public by design,
   and the rules in firestore.rules are what protect the data. */
window.CROCHETTO = {
  // Public connection details for accounts, messages and posts.
  firebase: {
    apiKey: 'AIzaSyAPQfFImJVglo2iLkYt9BTn52B_XtMCpkc',
    authDomain: 'crochetto-71c80.firebaseapp.com',
    projectId: 'crochetto-71c80',
    storageBucket: 'crochetto-71c80.firebasestorage.app',
    messagingSenderId: '829645408281',
    appId: '1:829645408281:web:71b5a979a406fae4974288'
  },
  // true shows the Continue with Google button. Turn Google on in Firebase first.
  google: false,
  // 'soft' = visitors can carry on after reading the note. 'strict' = they must allow Crochetto first. 'off' = no note.
  adblock: 'soft',
  // Filled by tools/build.py when you switch AdSense on.
  adsense: null
};
