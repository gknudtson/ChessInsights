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