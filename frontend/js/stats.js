export function formatEvaluation(score, isMate){
    let color;
    score = Math.round(score/10)/10;
    if (score > 0) {
        color = 'White';
    }else if (score < 0) {
        color = 'Black';
    }else {
        return "Even";
    }
    if (isMate) {
        return `${color} has mate`;
    }
    return `${color} +${Math.abs(score).toFixed(1)}`;
}

/**
 * Shows the engine's search stats in both copies of the stats panel.
 */
export function setStats(stats) {
    setStat("evaluation", formatEvaluation(stats.score, stats.is_mate));
    setStat("depth", stats.depth);
    setStat("positions", stats.positions.toLocaleString("en-US"));
    setStat("time", formatTime(stats.time_ms));
}

export function clearStats() {
    for (const name of ["evaluation", "depth", "positions", "time"]) {
        setStat(name, "—");
    }
}

/**
 * Writes one value into every element marked with the given data-stat name.
 */
function setStat(name, text) {
    document.querySelectorAll(`[data-stat="${name}"]`).forEach((element) => {
        element.textContent = text;
    });
}

function formatTime(ms) {
    return ms < 1000 ? `${ms} ms` : `${(ms / 1000).toFixed(1)} s`;
}
