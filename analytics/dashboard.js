(function () {
    "use strict";

    /* This is deliberately a simple client-side lock, as requested. Anyone
       who can read this file can see the password and bypass the login. */
    var ADMIN_PASSWORD = "bens-arcade-admin-2026!";
    var UNLOCK_KEY = "benArcadeCountsUnlocked.v1";
    var FIREBASE_APP_NAME = "ben-arcade-page-counts";
    var FIREBASE_SDK = "https://www.gstatic.com/firebasejs/11.6.1/";
    var COUNTS_PATH = "artifacts/games-d836d/public/data/analytics/pageCounts/v1";
    var FIREBASE_CONFIG = {
        apiKey: "AIzaSyDyMbSVjBTVStyRXOEo38IeMcM4LWTdJ-I",
        authDomain: "games-d836d.firebaseapp.com",
        databaseURL: "https://games-d836d-default-rtdb.firebaseio.com",
        projectId: "games-d836d",
        storageBucket: "games-d836d.firebasestorage.app",
        messagingSenderId: "228157907811",
        appId: "1:228157907811:web:c2a536b3b3bb6ade5e6956"
    };
    var DAY_MS = 24 * 60 * 60 * 1000;
    var numberFormat = new Intl.NumberFormat("en-US");
    var dateFormat = new Intl.DateTimeFormat("en-GB", {
        timeZone: "UTC",
        weekday: "short",
        day: "numeric",
        month: "short"
    });
    var longDateFormat = new Intl.DateTimeFormat("en-GB", {
        timeZone: "UTC",
        weekday: "short",
        day: "numeric",
        month: "short",
        year: "numeric"
    });

    var state = {
        unlocked: false,
        raw: {},
        pages: [],
        days: [],
        filter: "all",
        sort: "visits",
        query: "",
        servicePromise: null,
        unsubscribe: null
    };
    var el = {};

    document.addEventListener("DOMContentLoaded", init);

    function init() {
        [
            "login-screen", "login-form", "password-input", "login-error",
            "dashboard", "connection-status", "connection-text", "refresh-button",
            "logout-button", "week-label", "metric-browse", "metric-game-visits",
            "metric-plays", "metric-plays-note", "metric-makers", "metric-created",
            "metric-views", "metric-pages-note", "week-days", "page-search",
            "page-sort", "pages-body", "pages-empty", "count-all", "count-game",
            "count-browse", "count-lab"
        ].forEach(function (id) {
            el[id] = document.getElementById(id);
        });
        el.loginScreen = el["login-screen"];
        el.loginForm = el["login-form"];
        el.passwordInput = el["password-input"];
        el.loginError = el["login-error"];
        el.connectionStatus = el["connection-status"];
        el.connectionText = el["connection-text"];
        el.refreshButton = el["refresh-button"];
        el.logoutButton = el["logout-button"];
        el.weekLabel = el["week-label"];
        el.metricBrowse = el["metric-browse"];
        el.metricGameVisits = el["metric-game-visits"];
        el.metricPlays = el["metric-plays"];
        el.metricPlaysNote = el["metric-plays-note"];
        el.metricMakers = el["metric-makers"];
        el.metricCreated = el["metric-created"];
        el.metricViews = el["metric-views"];
        el.metricPagesNote = el["metric-pages-note"];
        el.weekDays = el["week-days"];
        el.pageSearch = el["page-search"];
        el.pageSort = el["page-sort"];
        el.pagesBody = el["pages-body"];
        el.pagesEmpty = el["pages-empty"];
        el.filterButtons = Array.prototype.slice.call(document.querySelectorAll("[data-filter]"));

        el.loginForm.addEventListener("submit", unlock);
        el.passwordInput.addEventListener("input", function () {
            el.loginError.textContent = "";
        });
        el.logoutButton.addEventListener("click", lock);
        el.refreshButton.addEventListener("click", refresh);
        el.pageSearch.addEventListener("input", function () {
            state.query = el.pageSearch.value.trim().toLowerCase();
            renderPages();
        });
        el.pageSort.addEventListener("change", function () {
            state.sort = el.pageSort.value;
            renderPages();
        });
        el.filterButtons.forEach(function (button) {
            button.addEventListener("click", function () {
                state.filter = button.getAttribute("data-filter");
                el.filterButtons.forEach(function (other) {
                    other.classList.toggle("is-active", other === button);
                });
                renderPages();
            });
        });

        setInterval(function () {
            if (state.unlocked) renderCounts();
        }, 60000);

        if (wasUnlocked()) {
            showDashboard();
        } else {
            showLogin();
        }
    }

    function wasUnlocked() {
        try {
            return sessionStorage.getItem(UNLOCK_KEY) === "unlocked";
        } catch (error) {
            return false;
        }
    }

    function rememberUnlock() {
        try {
            sessionStorage.setItem(UNLOCK_KEY, "unlocked");
        } catch (error) {
            /* The dashboard still works until this page is closed. */
        }
    }

    function unlock(event) {
        event.preventDefault();
        if (el.passwordInput.value !== ADMIN_PASSWORD) {
            el.loginError.textContent = "That password is not correct.";
            el.passwordInput.value = "";
            el.passwordInput.focus();
            return;
        }
        rememberUnlock();
        el.loginError.textContent = "";
        el.passwordInput.value = "";
        showDashboard();
    }

    function lock() {
        try {
            sessionStorage.removeItem(UNLOCK_KEY);
        } catch (error) {
            /* Nothing else is needed. */
        }
        state.unlocked = false;
        state.raw = {};
        if (state.unsubscribe) {
            state.unsubscribe();
            state.unsubscribe = null;
        }
        showLogin();
    }

    function showLogin() {
        el["dashboard"].hidden = true;
        el.loginScreen.hidden = false;
        setTimeout(function () {
            el.passwordInput.focus();
        }, 0);
    }

    function showDashboard() {
        state.unlocked = true;
        el.loginScreen.hidden = true;
        el["dashboard"].hidden = false;
        setConnection("loading", "Connecting…");
        connect();
    }

    function service() {
        if (state.servicePromise) return state.servicePromise;
        state.servicePromise = Promise.all([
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
            var signedIn = auth.currentUser
                ? Promise.resolve()
                : authModule.signInAnonymously(auth);
            return signedIn.then(function () {
                return {
                    database: databaseModule.getDatabase(app),
                    databaseModule: databaseModule
                };
            });
        }).catch(function (error) {
            state.servicePromise = null;
            throw error;
        });
        return state.servicePromise;
    }

    function connect() {
        if (state.unsubscribe) {
            state.unsubscribe();
            state.unsubscribe = null;
        }
        service().then(function (ready) {
            if (!state.unlocked) return;
            var countsRef = ready.databaseModule.ref(ready.database, COUNTS_PATH);
            state.unsubscribe = ready.databaseModule.onValue(countsRef, function (snapshot) {
                if (!state.unlocked) return;
                state.raw = snapshot.val() || {};
                setConnection("live", "Live");
                renderCounts();
            }, function () {
                if (!state.unlocked) return;
                setConnection("error", "Cannot read counts");
                showReadError();
            });
        }).catch(function () {
            if (state.unlocked) {
                setConnection("error", "Firebase unavailable");
                showLoadError();
            }
        });
    }

    function refresh() {
        setConnection("loading", "Refreshing…");
        service().then(function (ready) {
            if (!state.unlocked) return;
            return ready.databaseModule.get(
                ready.databaseModule.ref(ready.database, COUNTS_PATH)
            ).then(function (snapshot) {
                if (!state.unlocked) return;
                state.raw = snapshot.val() || {};
                setConnection("live", "Live");
                renderCounts();
            });
        }).catch(function () {
            if (state.unlocked) {
                setConnection("error", "Cannot read counts");
                showLoadError();
            }
        });
    }

    function setConnection(kind, text) {
        el.connectionStatus.className = "connection is-" + kind;
        el.connectionText.textContent = text;
    }

    function showReadError() {
        el.pagesBody.replaceChildren();
        el.pagesBody.parentElement.style.display = "none";
        el.pagesEmpty.hidden = false;
        el.pagesEmpty.querySelector("strong").textContent = "Firebase would not share the counts";
        el.pagesEmpty.querySelector("p").textContent = "Check the Realtime Database read rule and that anonymous sign-in is enabled.";
    }

    function showLoadError() {
        el.pagesBody.replaceChildren();
        el.pagesBody.parentElement.style.display = "none";
        el.pagesEmpty.hidden = false;
        el.pagesEmpty.querySelector("strong").textContent = "Could not reach Firebase";
        el.pagesEmpty.querySelector("p").textContent = "Check your connection and try the Refresh button.";
    }

    /* UTC Monday 00:00 through Sunday 23:59, matching the tracker. */
    function currentWeek(now) {
        var value = now instanceof Date ? now : new Date();
        var weekday = (value.getUTCDay() + 6) % 7;
        var monday = Date.UTC(
            value.getUTCFullYear(),
            value.getUTCMonth(),
            value.getUTCDate()
        ) - weekday * DAY_MS;
        var dates = [];
        var labels = [];
        for (var index = 0; index < 7; index += 1) {
            var date = new Date(monday + index * DAY_MS);
            dates.push(dateKey(date));
            labels.push(dateFormat.format(date));
        }
        return {
            dates: dates,
            labels: labels,
            today: weekday
        };
    }

    function dateKey(date) {
        return date.getUTCFullYear() + "-" + pad(date.getUTCMonth() + 1) + "-" + pad(date.getUTCDate());
    }

    function pad(number) {
        return number < 10 ? "0" + number : String(number);
    }

    function pathForKey(key) {
        try {
            var base64 = String(key).replace(/-/g, "+").replace(/_/g, "/");
            while (base64.length % 4) base64 += "=";
            var binary = atob(base64);
            var bytes = new Uint8Array(binary.length);
            for (var index = 0; index < binary.length; index += 1) {
                bytes[index] = binary.charCodeAt(index);
            }
            var path = new TextDecoder().decode(bytes);
            return path.charAt(0) === "/" ? path : "";
        } catch (error) {
            return "";
        }
    }

    function categoryFor(path) {
        if (/^\/games(?:\/|$)/.test(path) || path === "/add-game/play.html") return "game";
        if (path === "/add-game") return "lab";
        return "browse";
    }

    function labelFor(path) {
        if (path === "/") return "Arcade home";
        if (path === "/forum") return "Community forum";
        if (path === "/add-game") return "Game Lab";
        if (path === "/add-game/play.html") return "Practice game player";
        var game = path.match(/^\/games\/(.+)$/);
        if (game) {
            var slug = game[1].split("/").pop();
            try {
                slug = decodeURIComponent(slug);
            } catch (error) {
                /* Keep the readable encoded slug. */
            }
            return slug.replace(/[-_]+/g, " ").replace(/\b\w/g, function (letter) {
                return letter.toUpperCase();
            });
        }
        if (path === "/games") return "All games";
        return path.replace(/^\/|\/$/g, "") || "Home";
    }

    function number(value) {
        var parsed = Number(value);
        return Number.isFinite(parsed) && parsed > 0 ? parsed : 0;
    }

    function buildModel() {
        var week = currentWeek(new Date());
        var pages = [];
        var totals = {
            views: 0,
            visits: 0,
            plays: 0,
            makers: 0,
            created: 0,
            browseVisits: 0,
            gameVisits: 0,
            gamesWithPlays: 0
        };
        var days = week.dates.map(function (date, index) {
            return {
                index: index,
                date: date,
                label: week.labels[index],
                views: 0,
                visits: 0,
                plays: 0
            };
        });

        Object.keys(state.raw || {}).forEach(function (key) {
            var storedSlots = state.raw[key];
            if (!storedSlots || typeof storedSlots !== "object") return;
            var path = pathForKey(key);
            if (!path) return;
            var page = {
                key: key,
                path: path,
                label: labelFor(path),
                category: categoryFor(path),
                views: 0,
                visits: 0,
                plays: 0,
                makers: 0,
                created: 0
            };

            week.dates.forEach(function (date, weekday) {
                var slot = storedSlots[String(weekday)];
                if (!slot || typeof slot !== "object" || slot.date !== date) return;
                ["views", "visits", "plays", "makers", "created"].forEach(function (field) {
                    var value = number(slot[field]);
                    page[field] += value;
                    totals[field] += value;
                    if (field === "views" || field === "visits" || field === "plays") {
                        days[weekday][field] += value;
                    }
                });
            });

            if (page.views || page.visits || page.plays || page.makers || page.created) {
                pages.push(page);
                if (page.category === "browse") totals.browseVisits += page.visits;
                if (page.category === "game") {
                    totals.gameVisits += page.visits;
                    if (page.plays) totals.gamesWithPlays += 1;
                }
            }
        });

        state.pages = pages;
        state.days = days;
        state.week = week;
        state.totals = totals;
    }

    function renderCounts() {
        buildModel();
        renderSummary();
        renderWeek();
        renderPages();
    }

    function renderSummary() {
        var totals = state.totals;
        el.weekLabel.textContent =
            longDateFormat.format(new Date(state.week.dates[0] + "T00:00:00Z")) +
            " – " +
            longDateFormat.format(new Date(state.week.dates[6] + "T00:00:00Z"));
        el.metricBrowse.textContent = numberFormat.format(totals.browseVisits);
        el.metricGameVisits.textContent = numberFormat.format(totals.gameVisits);
        el.metricPlays.textContent = numberFormat.format(totals.plays);
        el.metricPlaysNote.textContent = "Across " + totals.gamesWithPlays + " " +
            (totals.gamesWithPlays === 1 ? "game" : "games");
        el.metricMakers.textContent = numberFormat.format(totals.makers);
        el.metricCreated.textContent = numberFormat.format(totals.created);
        el.metricViews.textContent = numberFormat.format(totals.views);
        el.metricPagesNote.textContent = "On " + state.pages.length + " " +
            (state.pages.length === 1 ? "page" : "pages");
    }

    function renderWeek() {
        var maxViews = state.days.reduce(function (maximum, day) {
            return Math.max(maximum, day.views);
        }, 0);
        el.weekDays.replaceChildren();

        state.days.forEach(function (day) {
            var row = document.createElement("div");
            row.className = "day-row" + (day.index === state.week.today ? " is-today" : "");

            var name = document.createElement("div");
            name.className = "day-name";
            name.textContent = day.label;
            if (day.index === state.week.today) {
                var now = document.createElement("small");
                now.textContent = "Today";
                name.appendChild(now);
            }

            var track = document.createElement("div");
            track.className = "day-track";
            var fill = document.createElement("div");
            fill.className = "day-fill";
            fill.style.width = (maxViews ? Math.round(day.views / maxViews * 100) : 0) + "%";
            track.appendChild(fill);

            var total = document.createElement("div");
            total.className = "day-total";
            var strong = document.createElement("b");
            strong.textContent = numberFormat.format(day.views);
            var caption = document.createElement("span");
            caption.textContent = day.views === 1 ? " view" : " views";
            total.append(strong, caption);

            var split = document.createElement("div");
            split.className = "day-split";
            split.textContent = numberFormat.format(day.visits) + " visits · " +
                numberFormat.format(day.plays) + " plays";

            row.append(name, track, total, split);
            el.weekDays.appendChild(row);
        });
    }

    function renderPages() {
        var counts = { all: state.pages.length, game: 0, browse: 0, lab: 0 };
        state.pages.forEach(function (page) {
            counts[page.category] += 1;
        });
        el["count-all"].textContent = counts.all;
        el["count-game"].textContent = counts.game;
        el["count-browse"].textContent = counts.browse;
        el["count-lab"].textContent = counts.lab;

        var pages = state.pages.filter(function (page) {
            if (state.filter !== "all" && page.category !== state.filter) return false;
            if (!state.query) return true;
            return (page.label + " " + page.path).toLowerCase().indexOf(state.query) !== -1;
        });
        pages.sort(sorter);
        el.pagesBody.replaceChildren();

        pages.forEach(function (page) {
            var row = document.createElement("tr");

            var pageCell = document.createElement("td");
            var pageWrap = document.createElement("div");
            pageWrap.className = "page-cell";
            var mark = document.createElement("span");
            mark.className = "page-mark";
            mark.textContent = initials(page.label);
            var text = document.createElement("span");
            var name = document.createElement("strong");
            name.textContent = page.label;
            var path = document.createElement("small");
            path.textContent = page.path;
            text.append(name, path);
            pageWrap.append(mark, text);
            pageCell.appendChild(pageWrap);

            var typeCell = document.createElement("td");
            var badge = document.createElement("span");
            badge.className = "type " + page.category;
            badge.textContent = page.category === "lab" ? "Game Lab" : page.category;
            typeCell.appendChild(badge);

            row.append(
                pageCell,
                typeCell,
                countCell(page.views),
                countCell(page.visits),
                countCell(page.plays),
                countCell(page.makers),
                countCell(page.created)
            );
            el.pagesBody.appendChild(row);
        });

        if (!pages.length) {
            el.pagesEmpty.hidden = false;
            el.pagesEmpty.querySelector("strong").textContent = state.pages.length
                ? "No pages match this view"
                : "No page counts yet";
            el.pagesEmpty.querySelector("p").textContent = state.pages.length
                ? "Try another search or page type."
                : "Visit the public site in another tab and the first counters will appear here.";
            el.pagesBody.parentElement.style.display = "none";
        } else {
            el.pagesEmpty.hidden = true;
            el.pagesBody.parentElement.style.display = "";
        }
    }

    function countCell(value) {
        var cell = document.createElement("td");
        cell.className = "number" + (value ? "" : " zero");
        cell.textContent = value ? numberFormat.format(value) : "—";
        return cell;
    }

    function initials(label) {
        var words = String(label).trim().split(/\s+/);
        if (words.length > 1) return (words[0].charAt(0) + words[1].charAt(0)).toUpperCase();
        return String(label).slice(0, 2).toUpperCase();
    }

    function sorter(left, right) {
        if (state.sort === "name") return left.label.localeCompare(right.label);
        var field = state.sort;
        if (right[field] !== left[field]) return right[field] - left[field];
        if (right.visits !== left.visits) return right.visits - left.visits;
        if (right.views !== left.views) return right.views - left.views;
        return left.label.localeCompare(right.label);
    }
}());
