# Crochetto website

A free, static website. Hosted on GitHub Pages, with accounts, messages and posts in Firebase (free Spark plan).

**Change words or patterns:** edit `tools/build.py`, `tools/patterns.json` or `tools/stitches.json`, then run
`python3 tools/build.py`.

**Posts and videos:** use the dashboard at `admin.html`. No code needed.

**Switch on accounts, messages and the dashboard**
1. Create a Firebase project on the Spark plan. Do not add a billing account.
2. Authentication: turn on Google and Email/Password. Set the password policy to at least 10 characters. Under Settings, add `crochetto.github.io` to the authorized domains.
3. Firestore: create a database in production mode and publish the contents of `firestore.rules`.
4. Add a web app and copy its config into `firebase:` in `js/config.js`.
5. Open `admin.html`, sign in with Google and copy the user ID it shows. In Firestore, create a collection `admins` with a document whose ID is that user ID.

**Ad blocker note:** in `js/config.js`, `adblock` can be `soft`, `strict` or `off`.

**AdSense, later**
1. Get your own domain, connect it in GitHub Pages and rebuild with its address in `SITE_URL`.
2. Add the site in AdSense. After approval, rebuild with `ADSENSE=ca-pub-...`. This adds the ad code, `ads.txt` and the new privacy text.
3. Publish a consent message in AdSense under Privacy & messaging before showing ads in Europe and the UK.

**Visitor numbers:** `js/site.js` adds one small record per visit to `hits`. The dashboard turns finished days into summaries in `stats` and deletes the records. The free Firebase plan allows 20,000 writes a day.

**Edited pages:** the dashboard stores your version in `pages`; `js/posts.js` puts it in place of the built-in text.
