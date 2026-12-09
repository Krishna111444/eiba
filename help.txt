# CleanSight public web app

Open [CleanSight](https://krishna111444.github.io/eiba/) in a browser. The share link works without installing an app.

## What you can use

- **Scan a place.** Photograph a littered area or describe it without a photo. The experimental on-device model suggests plastic, paper, metal, glass, organic waste and other waste. Confirm or correct the materials, then optionally select conditions you observed and choose **Confirm and show pathways**. Illustrated cards explain possible exposure mechanisms and practical actions. Materials alone do not trigger a disease example.
- **Sanitation illustrations.** Choose spitting or public urination in the place review, or open [spitting](https://krishna111444.github.io/eiba/#health/spitting) and [public urination](https://krishna111444.github.io/eiba/#health/urination) in Health Lens. Change the hypothetical conditions or intervention to see the illustration change. A photo cannot establish bodily fluids, pathogens, disease or individual infection risk. Avoid photographing or identifying people.
- **Citizen tools.** Look up India's national sorting guidance, scan a photo on your device, explore Health Lens and play EcoQuest.
- **Private tools.** Draft a litter observation and follow-up in Live Earth, prepare text for a report and track a personal action. Saved observations and activity use browser storage. Photos picked for drafts are previews for the current page session. Download private drafts before clearing this site's data.
- **Research.** Search 10 cited evidence summaries, read the methods documents and explore the historical OpenLitterMap snapshot. OpenLitterMap consists of voluntary submissions, and the snapshot has uneven geographic coverage.
- **Project observations.** The public project release is empty. CSV and GeoJSON downloads contain zero CleanSight observations.

Environmental lookups, field measurement calculators, sending scan measurements and viewing locally held municipal preview records require the local Python service. The public web app has no operator login, study enrolment or municipal ticketing connection.

## Install on your device

Open the share link, then use **Install app** when the browser shows it. The browser menu also provides installation on supported devices.

- **iPhone or iPad.** In Safari, open the share menu and choose **Add to Home Screen**. Turn on **Open as Web App** if shown and tap **Add**. [Apple guide](https://support.apple.com/guide/iphone/bookmark-a-website-iph42ab2f3a7/ios)
- **Android.** In Chrome, open the menu, choose **Install and create shortcut**, then **Install**. [Chrome for Android guide](https://support.google.com/chrome/answer/9658361?co=GENIE.Platform%3DAndroid)
- **Desktop.** Use the install icon in the address bar when it appears. In Chrome, choose **Cast, save, and share** → **Install page as app**. On Edge, choose **More tools** → **Apps** → **Install this site as an app**. [Chrome guide](https://support.google.com/chrome/answer/9658361?co=GENIE.Platform%3DDesktop), [Edge guide](https://support.microsoft.com/en-us/edge/install-manage-or-uninstall-apps-in-microsoft-edge)

Load the app online before using offline features. After the browser caches the app, the disposal guide, private tools, learning and bundled research material can open offline. Photo scanning downloads a model and its runtime, and the interactive maps load a mapping library and public basemap over the internet.

## Build and preview

From the project checkout, run:

```sh
python scripts/build_pages.py _site
```

Use a fresh or empty output directory for each build. Publish the contents of `_site` at the GitHub Pages project URL. The build uses relative paths for assets, application routes, the manifest and the service worker.

To test the production path locally, build into an empty directory named `eiba` inside a scratch directory and serve its parent:

```sh
python scripts/build_pages.py ./pages-preview/eiba
python -m http.server 8090 --directory ./pages-preview
```

Open [the prefixed preview](http://localhost:8090/eiba/). The build copies an explicit allowlist of browser assets and public documents, exports the curated citations and creates the empty release. It reads data only from the cited evidence source and the checked-in public snapshot. For API-backed development, start the existing FastAPI app as described in the [README](README.md).
