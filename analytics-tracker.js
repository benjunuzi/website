/* Ben's Arcade page counts.

   This is deliberately an aggregate counter, not an event log. Realtime
   Database holds seven weekday slots per page. A slot is reset in place when
   its weekday comes around again, so storage stays bounded without a cleanup
   server or scheduled function.

   Nothing in this file blocks a page: unavailable storage, a blocked SDK or a
   failed Firebase write is ignored. */
(function (root) {
    "use strict";

    var FIREBASE_CONFIG = {
        apiKey: "AIzaSyDyMbSVjBTVStyRXOEo38IeMcM4LWTdJ-I",
        authDomain: "games-d836d.firebaseapp.com",
        databaseURL: "https://games-d836d-default-rtdb.firebaseio.com",
        projectId: "games-d836d",
        storageBucket: "games-d836d.firebasestorage.app",
        messagingSenderId: "228157907811",
        appId: "1:228157907811:web:c2a536b3b3bb6ade5e6956"
    };
    var FIREBASE_APP_NAME = "ben-arcade-page-counts";
    var FIREBASE_SDK = "https://www.gstatic.com/firebasejs/11.6.1/";
    var COUNTS_PATH = "artifacts/games-d836d/public/data/analytics/pageCounts/v1";

    /* UTC gives every visitor the same Monday-to-Sunday boundary. */
    function periodFor(date) {
        var value = date instanceof Date ? date : new Date(date);
        var year = value.getUTCFullYear();
        var month = value.getUTCMonth();
        var day = value.getUTCDate();
        var mondayBasedDay = (value.getUTCDay() + 6) % 7;
        return {
            weekday: mondayBasedDay,
            date: year + "-" + pad(month + 1) + "-" + pad(day)
        };
    }

    function pad(number) {
        return number < 10 ? "0" + number : String(number);
    }

    function normalizePath(value) {
        var raw = String(value == null ? "" : value).split(/[?#]/)[0] || "/";
        if (raw.charAt(0) !== "/") raw = "/" + raw;
        raw = raw.replace(/\/{2,}/g, "/");
        if (raw === "/index.html") raw = "/";
        raw = raw.replace(/\/index\.html$/, "/");
        if (raw.length > 1) raw = raw.replace(/\/+$/, "");
        return raw || "/";
    }

    /* Firebase keys cannot contain "/" or ".". Base64url is reversible, so a
       dashboard can turn a page key back into its path without a lookup
       table. */
    function pageKeyFor(path) {
        var bytes = new TextEncoder().encode(normalizePath(path));
        var binary = "";
        for (var index = 0; index < bytes.length; index += 1) {
            binary += String.fromCharCode(bytes[index]);
        }
        return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
    }

    function pathForKey(key) {
        var base64 = String(key || "").replace(/-/g, "+").replace(/_/g, "/");
        while (base64.length % 4) base64 += "=";
        var binary = atob(base64);
        var bytes = new Uint8Array(binary.length);
        for (var index = 0; index < binary.length; index += 1) {
            bytes[index] = binary.charCodeAt(index);
        }
        return new TextDecoder().decode(bytes);
    }

    /* Pure helper used by the Realtime Database transaction. A different date
       in the same weekday slot means another week, so old counts are dropped
       rather than carried forward. */
    function nextCounts(current, date, changes) {
        var next = {};
        if (current && current.date === date) {
            next = Object.assign({}, current);
        } else {
            next.date = date;
        }
        next.date = date;
        Object.keys(changes || {}).forEach(function (name) {
            var delta = Number(changes[name]) || 0;
            if (!delta) return;
            next[name] = Math.max(0, (Number(next[name]) || 0) + delta);
        });
        return next;
    }

    if (typeof module !== "undefined" && module.exports) {
        module.exports = {
            normalizePath: normalizePath,
            pageKeyFor: pageKeyFor,
            pathForKey: pathForKey,
            periodFor: periodFor,
            nextCounts: nextCounts
        };
    }

    if (typeof window === "undefined" || typeof document === "undefined") return;
    if (window.BenAnalytics || window.BEN_ANALYTICS_DISABLED === true) return;

    function noop() {}
    var disabled = location.protocol !== "http:" && location.protocol !== "https:";
    disabled = disabled || /^(localhost|127\.0\.0\.1|\[?::1\]?|0\.0\.0\.0)$/i.test(location.hostname);
    disabled = disabled || /\.localhost$/i.test(location.hostname);

    if (disabled) {
        window.BenAnalytics = {
            configure: noop,
            markMaking: noop,
            markPlaying: noop,
            recordGameCreated: noop
        };
        return;
    }

    var memoryClaims = Object.create(null);
    var viewed = Object.create(null);
    var servicePromise = null;
    var current = {
        activity: "site",
        path: "/",
        title: document.title || "Ben's Arcade",
        category: "",
        gameId: ""
    };
    var playListenerInstalled = false;
    var playCounted = false;
    var makingCounted = false;
    var creationReported = false;

    function clean(value, maximum) {
        return String(value == null ? "" : value).replace(/\s+/g, " ").trim().slice(0, maximum);
    }

    /* A claim is stored for this tab session only. It prevents a reload in
       the same tab from turning one visit, play or maker into several. */
    function claim(name) {
        var storageKey = "benArcadeCount." + name;
        try {
            if (sessionStorage.getItem(storageKey)) return false;
            sessionStorage.setItem(storageKey, "1");
            return true;
        } catch (error) {
            if (memoryClaims[storageKey]) return false;
            memoryClaims[storageKey] = true;
            return true;
        }
    }

    function service() {
        if (servicePromise) return servicePromise;
        servicePromise = Promise.all([
            import(FIREBASE_SDK + "firebase-app.js"),
            import(FIREBASE_SDK + "firebase-auth.js"),
            import(FIREBASE_SDK + "firebase-database.js")
        ]).then(function (modules) {
            var appModule = modules[0];
            var authModule = modules[1];
            var databaseModule = modules[2];
            var app = appModule.getApps().some(function (existing) {
                return existing.name === FIREBASE_APP_NAME;
            }) ? appModule.getApp(FIREBASE_APP_NAME) : appModule.initializeApp(FIREBASE_CONFIG, FIREBASE_APP_NAME);
            var auth = authModule.getAuth(app);
            var database = databaseModule.getDatabase(app);
            var signedIn = auth.currentUser
                ? Promise.resolve()
                : authModule.signInAnonymously(auth);
            return signedIn.then(function () {
                return { database: database, databaseModule: databaseModule };
            });
        }).catch(function () {
            servicePromise = null;
            return null;
        });
        return servicePromise;
    }

    function addCounts(path, changes) {
        var period = periodFor(new Date());
        var pageKey = pageKeyFor(path);
        return service().then(function (ready) {
            if (!ready) return;
            var slot = ready.databaseModule.ref(
                ready.database,
                COUNTS_PATH + "/" + pageKey + "/" + period.weekday
            );
            return ready.databaseModule.runTransaction(slot, function (stored) {
                return nextCounts(stored, period.date, changes);
            }, { applyLocally: false }).catch(noop);
        }).catch(noop);
    }

    function targetIsGameUi(target) {
        if (!target || typeof target.closest !== "function") return false;
        if (target.closest("#ben-arcade-gamebar")) return true;
        if (target.closest("a[href]")) return true;
        var typing = target.closest("input, textarea, select, [contenteditable='true']");
        return Boolean(typing);
    }

    function noteGameInteraction(event) {
        if (current.activity !== "game" || playCounted) return;
        if (event.type === "keydown") {
            if (event.metaKey || event.ctrlKey || event.altKey) return;
        }
        if (event.type === "pointerdown" &&
            (event.target === document.body || event.target === document.documentElement)) return;
        if (targetIsGameUi(event.target)) return;
        playCounted = true;
        if (claim(pageKeyFor(current.path) + ".play")) {
            addCounts(current.path, { plays: 1 });
        }
    }

    function wireFrame(frame) {
        try {
            var frameDocument = frame.contentDocument;
            if (!frameDocument || frameDocument.__benCountsWired) return;
            frameDocument.__benCountsWired = true;
            frameDocument.addEventListener("pointerdown", noteGameInteraction, true);
            frameDocument.addEventListener("keydown", noteGameInteraction, true);
        } catch (error) {
            /* A cross-origin frame reports its own page views. */
        }
    }

    function watchGameInteractions() {
        if (playListenerInstalled) return;
        playListenerInstalled = true;
        document.addEventListener("pointerdown", noteGameInteraction, {
            capture: true,
            passive: true
        });
        document.addEventListener("keydown", noteGameInteraction, true);

        function scan() {
            var frames = document.querySelectorAll("iframe");
            for (var index = 0; index < frames.length; index += 1) {
                if (!frames[index].__benCountsWatched) {
                    frames[index].__benCountsWatched = true;
                    frames[index].addEventListener("load", function (event) {
                        wireFrame(event.currentTarget);
                    });
                }
                wireFrame(frames[index]);
            }
        }
        scan();
        if (typeof MutationObserver === "function") {
            new MutationObserver(scan).observe(document.documentElement, { childList: true, subtree: true });
        }
    }

    function configure(next) {
        next = next || {};
        var activity = clean(next.activity || "site", 12).toLowerCase();
        if (["site", "game", "lab"].indexOf(activity) === -1) activity = "site";
        var path = normalizePath(next.path || location.pathname);
        var pathChanged = path !== current.path;
        if (pathChanged) {
            playCounted = false;
            makingCounted = false;
            creationReported = false;
        }

        current = {
            activity: activity,
            path: path,
            title: clean(next.title || document.title || "Ben's Arcade", 80),
            category: clean(next.category || "", 24),
            gameId: clean(next.gameId || "", 80)
        };
        if (activity === "game") watchGameInteractions();

        /* Repeated configure calls happen on game and practice-game pages.
           Only the first call for a path is a new page view. */
        if (viewed[path]) return;
        viewed[path] = true;
        var firstVisit = claim(pageKeyFor(path) + ".visit");
        addCounts(path, firstVisit ? { views: 1, visits: 1 } : { views: 1 });
    }

    function markPlaying() {
        noteGameInteraction({ type: "manual", target: null });
    }

    function markMaking() {
        if (current.activity !== "lab" || makingCounted) return;
        makingCounted = true;
        if (claim(pageKeyFor(current.path) + ".maker")) {
            addCounts(current.path, { makers: 1 });
        }
    }

    function recordGameCreated() {
        if (current.activity !== "lab" || creationReported) return;
        creationReported = true;
        var changes = { created: 1 };
        if (!makingCounted && claim(pageKeyFor(current.path) + ".maker")) {
            makingCounted = true;
            changes.makers = 1;
        }
        addCounts(current.path, changes);
    }

    window.BenAnalytics = {
        configure: configure,
        markMaking: markMaking,
        markPlaying: markPlaying,
        recordGameCreated: recordGameCreated
    };

    /* New pages are covered as soon as they include this script. Current
       pages call configure explicitly, so this is only a fallback. */
    function autoConfigure() {
        if (Object.keys(viewed).length) return;
        var path = normalizePath(location.pathname);
        var activity = /^\/games\//.test(path) || path === "/add-game/play.html" ? "game" : "site";
        configure({ activity: activity, path: path, title: document.title });
    }
    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", autoConfigure, { once: true });
    } else {
        setTimeout(autoConfigure, 0);
    }
}(typeof window !== "undefined" ? window : globalThis));
