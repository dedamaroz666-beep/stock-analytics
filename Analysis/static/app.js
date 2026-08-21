// ============================================================
// GLOBAL
// ============================================================

let groupCounter = 0;


// ============================================================
// PERIOD NAMES
// ============================================================

const PERIOD_NAMES = {
    "2w": "2 Weeks",
    "1m": "1 Month",
    "3m": "3 Months",
    "6m": "6 Months",
    "ytd": "YTD",
    "1y": "1 Year"
};


// ============================================================
// FORMATTERS
// ============================================================

function formatPercent(value) {

    if (
        value === null ||
        value === undefined ||
        !Number.isFinite(Number(value))
    ) {
        return "—";
    }

    return (
        Number(value) * 100
    ).toFixed(2) + "%";
}


function formatNumber(value, decimals = 3) {

    if (
        value === null ||
        value === undefined ||
        !Number.isFinite(Number(value))
    ) {
        return "—";
    }

    return Number(value).toFixed(decimals);
}


// ============================================================
// INITIALIZATION
// ============================================================

document.addEventListener("DOMContentLoaded", () => {

    initializeTheme();


    const themeButton =
        document.getElementById("themeToggle");

    if (themeButton) {

        themeButton.addEventListener(
            "click",
            toggleTheme
        );

    }


    const addGroupButton =
        document.getElementById("addGroupButton");

    if (addGroupButton) {

        addGroupButton.addEventListener(
            "click",
            addGroup
        );

    }


    const calculateButton =
        document.getElementById("calculateButton");

    if (calculateButton) {

        calculateButton.addEventListener(
            "click",
            calculateGroups
        );

    }


    addGroup();

});


// ============================================================
// THEME
// ============================================================

const THEME_KEY = "stockAnalyticsTheme";


function initializeTheme() {

    const savedTheme =
        localStorage.getItem(THEME_KEY);

    const isLight =
        savedTheme === "light";

    document.body.classList.toggle(
        "light-theme",
        isLight
    );

    updateThemeButton();
}


function toggleTheme() {

    const isLight =
        document.body.classList.toggle(
            "light-theme"
        );

    localStorage.setItem(
        THEME_KEY,
        isLight ? "light" : "dark"
    );

    updateThemeButton();
}


function updateThemeButton() {

    const button =
        document.getElementById(
            "themeToggle"
        );

    if (!button) {
        return;
    }

    const isLight =
        document.body.classList.contains(
            "light-theme"
        );

    button.textContent =
        isLight
            ? "🌙 Dark"
            : "☀ Light";
}


// ============================================================
// ADD GROUP
// ============================================================

function addGroup() {

    groupCounter++;

    const groupId =
        groupCounter;

    const groupsContainer =
        document.getElementById("groups");

    if (!groupsContainer) {
        return;
    }


    const group =
        document.createElement("div");

    group.className =
        "asset-group";

    group.dataset.groupId =
        groupId;


    group.innerHTML = `

        <div class="group-top">

            <div class="group-title">

                <span class="group-number">
                    ${groupId}
                </span>

                <input
                    class="group-name"
                    value="Group ${groupId}"
                    placeholder="Group name"
                    autocomplete="off"
                >

            </div>

            <button
                class="remove-group"
                type="button"
                title="Remove group"
            >
                ×
            </button>

        </div>


        <div
            class="assets"
            id="assets-${groupId}"
        ></div>


        <button
            class="add-asset-button"
            type="button"
        >
            + Add Asset
        </button>

    `;


    groupsContainer.appendChild(group);


    const removeGroupButton =
        group.querySelector(
            ".remove-group"
        );

    if (removeGroupButton) {

        removeGroupButton.addEventListener(
            "click",
            function () {
                removeGroup(this);
            }
        );

    }


    const addAssetButton =
        group.querySelector(
            ".add-asset-button"
        );

    if (addAssetButton) {

        addAssetButton.addEventListener(
            "click",
            function () {
                addAsset(groupId);
            }
        );

    }


    addAsset(groupId);
}


// ============================================================
// REMOVE GROUP
// ============================================================

function removeGroup(button) {

    const group =
        button.closest(".asset-group");

    if (!group) {
        return;
    }

    group.remove();

    renumberGroups();
}


// ============================================================
// RENUMBER GROUPS
// ============================================================

function renumberGroups() {

    const groups =
        document.querySelectorAll(
            ".asset-group"
        );

    groups.forEach(
        (group, index) => {

            const numberElement =
                group.querySelector(
                    ".group-number"
                );

            if (numberElement) {

                numberElement.textContent =
                    index + 1;

            }

        }
    );
}


// ============================================================
// ADD ASSET
// ============================================================

function addAsset(groupId) {

    const container =
        document.getElementById(
            `assets-${groupId}`
        );

    if (!container) {
        return;
    }


    const asset =
        document.createElement("div");

    asset.className =
        "asset-row";


    asset.innerHTML = `

        <input
            class="asset-input"
            placeholder="Ticker"
            autocomplete="off"
            autocorrect="off"
            autocapitalize="characters"
            spellcheck="false"
        >


        <div class="asset-move">

            <input
                class="asset-move-input"
                type="number"
                step="0.1"
                placeholder="Actual Move"
                autocomplete="off"
                inputmode="decimal"
            >

            <span>%</span>

        </div>


        <button
            class="remove-asset"
            type="button"
            title="Remove asset"
        >
            ×
        </button>

    `;


    container.appendChild(asset);


    const tickerInput =
        asset.querySelector(
            ".asset-input"
        );


    const moveInput =
        asset.querySelector(
            ".asset-move-input"
        );


    const removeButton =
        asset.querySelector(
            ".remove-asset"
        );


    removeButton.addEventListener(
        "click",
        function () {
            removeAsset(this);
        }
    );


    // ========================================================
    // ENTER ON TICKER -> MOVE
    // ========================================================

    tickerInput.addEventListener(
        "keydown",
        function (event) {

            if (event.key !== "Enter") {
                return;
            }

            event.preventDefault();

            moveInput.focus();

        }
    );


    // ========================================================
    // ENTER ON MOVE -> NEXT TICKER
    // ========================================================

    moveInput.addEventListener(
        "keydown",
        function (event) {

            if (event.key !== "Enter") {
                return;
            }

            event.preventDefault();


            const group =
                asset.closest(
                    ".asset-group"
                );

            if (!group) {
                return;
            }


            const rows = [
                ...group.querySelectorAll(
                    ".asset-row"
                )
            ];


            const currentIndex =
                rows.indexOf(asset);


            if (
                currentIndex ===
                rows.length - 1
            ) {

                addAsset(
                    group.dataset.groupId
                );

                return;
            }


            const nextTicker =
                rows[
                    currentIndex + 1
                ]?.querySelector(
                    ".asset-input"
                );


            if (nextTicker) {
                nextTicker.focus();
            }

        }
    );


    tickerInput.focus();
}


// ============================================================
// REMOVE ASSET
// ============================================================

function removeAsset(button) {

    const asset =
        button.closest(
            ".asset-row"
        );

    if (!asset) {
        return;
    }


    const container =
        asset.parentElement;

    asset.remove();


    if (
        container &&
        container.children.length === 0
    ) {

        const group =
            container.closest(
                ".asset-group"
            );

        if (group) {

            addAsset(
                group.dataset.groupId
            );

        }

    }
}


// ============================================================
// COLLECT GROUPS
// ============================================================

function collectGroups() {

    const groups = {};


    document
        .querySelectorAll(".asset-group")
        .forEach(
            (group, index) => {

                const nameInput =
                    group.querySelector(
                        ".group-name"
                    );


                let name =
                    nameInput
                        ? nameInput.value.trim()
                        : "";


                if (!name) {
                    name = `Group ${index + 1}`;
                }


                const tickers = [];


                group
                    .querySelectorAll(
                        ".asset-input"
                    )
                    .forEach(
                        input => {

                            const ticker =
                                input.value
                                    .trim()
                                    .toUpperCase();


                            if (
                                ticker &&
                                !tickers.includes(
                                    ticker
                                )
                            ) {

                                tickers.push(
                                    ticker
                                );

                            }

                        }
                    );


                if (tickers.length) {
                    groups[name] = tickers;
                }

            }
        );


    return groups;
}


// ============================================================
// COLLECT INDIVIDUAL ACTUAL MOVES
// ============================================================

function collectAssetMoves() {

    const assetMoves = {};


    document
        .querySelectorAll(".asset-row")
        .forEach(
            row => {

                const tickerInput =
                    row.querySelector(
                        ".asset-input"
                    );


                const moveInput =
                    row.querySelector(
                        ".asset-move-input"
                    );


                if (
                    !tickerInput ||
                    !moveInput
                ) {
                    return;
                }


                const ticker =
                    tickerInput.value
                        .trim()
                        .toUpperCase();


                const move =
                    parseFloat(
                        moveInput.value
                    );


                if (
                    ticker &&
                    Number.isFinite(move)
                ) {

                    /*
                     * User enters:
                     *
                     * AFRM = +2.4
                     *
                     * Backend receives:
                     *
                     * AFRM = +0.024
                     */

                    assetMoves[ticker] =
                        move / 100;

                }

            }
        );


    return assetMoves;
}


// ============================================================
// CALCULATE
// ============================================================

async function calculateGroups() {

    const error =
        document.getElementById("error");

    if (error) {
        error.textContent = "";
    }


    const groups =
        collectGroups();


    const benchmarkInput =
        document.getElementById("benchmark");


    const benchmark =
        benchmarkInput
            ? benchmarkInput.value
                .trim()
                .toUpperCase()
            : "";


    const periodInput =
        document.getElementById("period");


    const period =
        periodInput
            ? periodInput.value
            : "1y";


    const benchmarkMoveInput =
        document.getElementById(
            "benchmarkMove"
        );


    const benchmarkMove =
        benchmarkMoveInput
            ? parseFloat(
                benchmarkMoveInput.value
            )
            : NaN;


    const assetMoves =
        collectAssetMoves();


    if (
        Object.keys(groups).length === 0
    ) {

        showError(
            "Добавьте хотя бы одну группу с активами."
        );

        return;
    }


    if (!benchmark) {

        showError(
            "Введите Market Asset."
        );

        return;
    }


    if (
        !Number.isFinite(
            benchmarkMove
        )
    ) {

        showError(
            "Введите ожидаемое движение benchmark."
        );

        return;
    }


    const allTickers =
        Object.values(groups).flat();


    if (
        allTickers.includes(
            benchmark
        )
    ) {

        showError(
            "Market Asset не должен находиться среди анализируемых активов."
        );

        return;
    }


    const loading =
        document.getElementById("loading");


    const results =
        document.getElementById("results");


    const button =
        document.getElementById(
            "calculateButton"
        );


    if (loading) {
        loading.style.display = "flex";
    }


    if (results) {
        results.style.display = "none";
    }


    if (button) {

        button.disabled = true;

        button.classList.add(
            "loading"
        );

    }


    try {

        const response =
            await fetch(
                "/api/calculate-groups",
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({

                        groups: groups,

                        benchmark:
                            benchmark,

                        reference:
                            benchmark,

                        period:
                            period,

                        /*
                         * SPY +0.8%
                         *
                         * Backend:
                         * 0.008
                         */

                        benchmark_move:
                            benchmarkMove / 100,

                        /*
                         * AFRM +2.4%
                         * NVDA +1.3%
                         * AMD  +0.9%
                         *
                         * Backend receives:
                         *
                         * {
                         *   AFRM: 0.024,
                         *   NVDA: 0.013,
                         *   AMD: 0.009
                         * }
                         */

                        asset_moves:
                            assetMoves

                    })
                }
            );


        let data;

        try {

            data =
                await response.json();

        } catch {

            throw new Error(
                `Server returned invalid response (${response.status}).`
            );

        }


        if (!response.ok) {

            let message =
                data?.error ||
                `Calculation failed (${response.status})`;


            if (
                Array.isArray(
                    data?.missing
                )
            ) {

                message +=
                    "\n\nMissing: " +
                    data.missing.join(", ");

            }


            throw new Error(
                message
            );
        }


        renderGroupResults(data);

    }

    catch (err) {

        console.error(
            "Calculation error:",
            err
        );

        showError(
            err.message ||
            "Calculation failed"
        );

    }

    finally {

        if (loading) {
            loading.style.display = "none";
        }

        if (button) {

            button.disabled = false;

            button.classList.remove(
                "loading"
            );

        }

    }
}


// ============================================================
// ERROR
// ============================================================

function showError(message) {

    const error =
        document.getElementById("error");

    if (error) {
        error.textContent =
            message || "";
    }
}


// ============================================================
// RENDER RESULTS
// ============================================================

function renderGroupResults(data) {

    const results =
        document.getElementById("results");

    if (!results) {
        return;
    }


    results.style.display =
        "block";


    const benchmark =
        data.benchmark ||
        data.reference ||
        "—";


    const period =
        data.period ||
        document.getElementById(
            "period"
        )?.value ||
        "1y";


    const benchmarkLabel =
        document.getElementById(
            "benchmarkLabel"
        );


    if (benchmarkLabel) {

        benchmarkLabel.textContent =
            `Market Asset: ${benchmark}`;

    }


    const betaBenchmark =
        document.getElementById(
            "betaBenchmark"
        );


    if (betaBenchmark) {

        betaBenchmark.textContent =
            `Market Asset: ${benchmark}`;

    }


    const resultPeriod =
        document.getElementById(
            "resultPeriod"
        );


    if (resultPeriod) {

        resultPeriod.textContent =
            PERIOD_NAMES[period] ||
            period;

    }


    const resultBenchmark =
        document.getElementById(
            "resultBenchmark"
        );


    if (resultBenchmark) {

        resultBenchmark.textContent =
            benchmark;

    }


    const periodStart =
        document.getElementById(
            "periodStart"
        );


    if (periodStart) {

        periodStart.textContent =
            data.period_start ||
            "—";

    }


    const periodEnd =
        document.getElementById(
            "periodEnd"
        );


    if (periodEnd) {

        periodEnd.textContent =
            data.period_end ||
            "—";

    }


    renderCorrelationMatrix(
        data.correlation || {}
    );


    renderBetaMatrix(
        data.beta || {}
    );


    renderExpectedRange(
        data.expected_range || {}
    );


    results.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}


// ============================================================
// CORRELATION MATRIX
// ============================================================

function renderCorrelationMatrix(matrix) {

    const table =
        document.getElementById(
            "correlationMatrix"
        );


    if (!table) {
        return;
    }


    table.innerHTML = "";


    const tickers =
        Object.keys(matrix || {});


    if (!tickers.length) {

        table.innerHTML = `
            <tr>
                <td>No correlation data</td>
            </tr>
        `;

        return;
    }


    const header =
        document.createElement("tr");


    header.innerHTML =
        `<th class="corner"></th>`;


    tickers.forEach(
        ticker => {

            const th =
                document.createElement("th");

            th.textContent =
                ticker;

            header.appendChild(th);

        }
    );


    table.appendChild(header);


    tickers.forEach(
        tickerX => {

            const row =
                document.createElement("tr");


            const label =
                document.createElement("th");


            label.textContent =
                tickerX;


            row.appendChild(label);


            tickers.forEach(
                tickerY => {

                    const value =
                        matrix[
                            tickerX
                        ]?.[
                            tickerY
                        ];


                    const cell =
                        document.createElement("td");


                    cell.textContent =
                        formatNumber(
                            value,
                            2
                        );


                    cell.style.background =
                        correlationColor(
                            value
                        );


                    cell.classList.add(
                        "matrix-value"
                    );


                    row.appendChild(cell);

                }
            );


            table.appendChild(row);

        }
    );
}


// ============================================================
// CORRELATION COLOR
// ============================================================

function correlationColor(value) {

    if (
        value === null ||
        value === undefined ||
        !Number.isFinite(Number(value))
    ) {
        return "rgba(120,120,120,0.15)";
    }


    const v =
        Math.max(
            -1,
            Math.min(
                1,
                Number(value)
            )
        );


    if (v >= 0) {

        return `
            rgba(
                34,
                197,
                94,
                ${0.12 + v * 0.58}
            )
        `;

    }


    return `
        rgba(
            239,
            68,
            68,
            ${0.12 + Math.abs(v) * 0.58}
        )
    `;
}


// ============================================================
// BETA MATRIX
// ============================================================

function renderBetaMatrix(beta) {

    const table =
        document.getElementById(
            "betaMatrix"
        );


    if (!table) {
        return;
    }


    table.innerHTML = "";


    const tickers =
        Object.keys(beta || {});


    if (!tickers.length) {

        table.innerHTML = `
            <tr>
                <td colspan="100%">
                    No beta data
                </td>
            </tr>
        `;

        return;
    }


    const header =
        document.createElement("tr");


    header.innerHTML =
        `<th class="corner"></th>`;


    tickers.forEach(
        ticker => {

            const th =
                document.createElement("th");

            th.textContent =
                ticker;

            header.appendChild(th);

        }
    );


    table.appendChild(header);


    tickers.forEach(
        tickerX => {

            const row =
                document.createElement("tr");


            const label =
                document.createElement("th");


            label.textContent =
                tickerX;


            row.appendChild(label);


            tickers.forEach(
                tickerY => {

                    const value =
                        beta[
                            tickerX
                        ]?.[
                            tickerY
                        ];


                    const cell =
                        document.createElement("td");


                    cell.textContent =
                        formatNumber(
                            value,
                            3
                        );


                    cell.classList.add(
                        "matrix-value"
                    );


                    cell.style.background =
                        betaColor(
                            value
                        );


                    row.appendChild(cell);

                }
            );


            table.appendChild(row);

        }
    );
}


// ============================================================
// BETA COLOR
// ============================================================

function betaColor(value) {

    if (
        value === null ||
        value === undefined ||
        !Number.isFinite(Number(value))
    ) {

        return "rgba(120,120,120,0.15)";
    }


    const v =
        Number(value);


    if (
        Math.abs(v - 1) < 0.000001
    ) {

        return "rgba(59,130,246,0.35)";
    }


    if (v > 1) {

        const alpha =
            Math.min(
                0.70,
                0.18 +
                (v - 1) * 0.20
            );


        return `
            rgba(
                245,
                158,
                11,
                ${alpha}
            )
        `;

    }


    const alpha =
        Math.min(
            0.60,
            0.12 +
            Math.abs(1 - v) * 0.25
        );


    return `
        rgba(
            59,
            130,
            246,
            ${alpha}
        )
    `;
}


// ============================================================
// EXPECTED RANGE
// ============================================================

function renderExpectedRange(results) {

    const table =
        document.getElementById(
            "expectedRangeTable"
        );

const wrapper =
    table?.closest(".table-wrapper");

if (wrapper) {
    wrapper.classList.add(
        "expected-range-wrapper"
    );
}

    if (!table) {
        return;
    }


    table.innerHTML = "";


    const tickers =
        Object.keys(results || {});


    if (!tickers.length) {

        table.innerHTML = `
            <tr>
                <td colspan="10">
                    No expected range data
                </td>
            </tr>
        `;

        return;
    }


    tickers.forEach(
        ticker => {

            const item =
                results[ticker];


            const row =
                document.createElement("tr");


            if (!item) {

                row.innerHTML = `

                    <td class="asset-name">
                        ${ticker}
                    </td>

                    <td colspan="9">
                        Insufficient data
                    </td>

                `;

                table.appendChild(row);

                return;
            }


            // ====================================================
            // VALUES
            // ====================================================

            const beta =
                Number(item.beta);


            const marketMove =
                Number(item.benchmark_move);


            const actualMove =
                Number(item.actual_move);


            const volatility =
                Number(item.volatility);


            // ====================================================
            // EXPECTED MOVE
            //
            // Expected Move = Beta × Market Move
            // ====================================================

            let expectedMove =
                Number(
                    item.expected_stock_move ??
                    item.expected_return
                );


            if (
                !Number.isFinite(expectedMove) &&
                Number.isFinite(beta) &&
                Number.isFinite(marketMove)
            ) {

                expectedMove =
                    beta * marketMove;

            }


            // ====================================================
            // DIFFERENCE
            //
            // Difference = Actual − Expected
            // ====================================================

            let difference =
                Number(item.difference);


            if (
                !Number.isFinite(difference) &&
                Number.isFinite(actualMove) &&
                Number.isFinite(expectedMove)
            ) {

                difference =
                    actualMove - expectedMove;

            }


            // ====================================================
            // NORMALIZED
            //
            // Normalized = Difference / Volatility
            // ====================================================

            let normalized =
                Number(item.normalized);


            if (
                !Number.isFinite(normalized) &&
                Number.isFinite(difference) &&
                Number.isFinite(volatility) &&
                volatility !== 0
            ) {

                normalized =
                    difference / volatility;

            }


            // ====================================================
            // DIFFERENCE COLOR
            // ====================================================

            let differenceClass = "";


            if (Number.isFinite(difference)) {

                if (difference > 0) {

                    differenceClass =
                        "positive";

                } else if (difference < 0) {

                    differenceClass =
                        "negative";

                }

            }


            // ====================================================
            // NORMALIZED COLOR
            // ====================================================

            let normalizedClass = "";


            if (Number.isFinite(normalized)) {

                if (normalized > 0) {

                    normalizedClass =
                        "positive";

                } else if (normalized < 0) {

                    normalizedClass =
                        "negative";

                }

            }


            // ====================================================
            // ROW
            // ====================================================

            row.innerHTML = `

                <td class="asset-name">
                    ${ticker}
                </td>


                <td class="beta-value">
                    ${formatNumber(
                        beta,
                        3
                    )}
                </td>


                <td>
                    ${formatPercent(
                        marketMove
                    )}
                </td>


                <td class="expected-move">
                    ${formatPercent(
                        expectedMove
                    )}
                </td>


                <td class="actual-move">
                    ${formatPercent(
                        actualMove
                    )}
                </td>


                <td class="${differenceClass}">
                    ${formatPercent(
                        difference
                    )}
                </td>


                <td class="${normalizedClass} normalized-value">
                    ${
                        Number.isFinite(normalized)
                            ? formatNumber(normalized, 2)
                            : "—"
                    }
                </td>


                <td>
                    ${formatPercent(
                        volatility
                    )}
                </td>


                <td>
                    ${formatPercent(
                        item.residual_volatility
                    )}
                </td>


                <td>
                    ${
                        item.observations ??
                        "—"
                    }
                </td>

            `;


            table.appendChild(row);

        }
    );
}

// ============================================================
// EXPECTED RANGE TOOLTIPS
// ============================================================

document.addEventListener("DOMContentLoaded", () => {

    const tooltipHeaders =
        document.querySelectorAll(
            ".tooltip-header"
        );


    tooltipHeaders.forEach(header => {

        const title =
            header.dataset.tooltipTitle || "";

        const text =
            header.dataset.tooltipText || "";


        const tooltip =
            document.createElement("div");

        tooltip.className =
            "expected-tooltip";


        tooltip.innerHTML = `
            <div class="expected-tooltip-title">
                ${title}
            </div>

            <div class="expected-tooltip-text">
                ${text}
            </div>
        `;


        document.body.appendChild(
            tooltip
        );


        header.addEventListener(
            "mouseenter",
            () => {

                const rect =
                    header.getBoundingClientRect();


                tooltip.style.left =
                    `${rect.left + rect.width / 2}px`;

                tooltip.style.top =
                    `${rect.bottom + 10}px`;


                tooltip.classList.add(
                    "visible"
                );

            }
        );


        header.addEventListener(
            "mouseleave",
            () => {

                tooltip.classList.remove(
                    "visible"
                );

            }
        );

    });

});