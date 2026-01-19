flatpickr("#dateFilter1", {
    dateFormat: "Y-m-d",
});

flatpickr("#dateFilter2", {
    dateFormat: "Y-m-d",
});

document.getElementById("clearBtn").addEventListener("click", function () {
    document.querySelector("form").reset();

    document.getElementById("dateFilter1").value = "";
    document.getElementById("dateFilter2").value = "";

    window.location.replace(window.location);
});

class HistogramChart {
    constructor(containerId, data) {
        this.containerId = containerId;
        this.data = data;
    }

    calculateMean() {
        const totalFrequency = this.data.highcharts_data.reduce(
            (sum, point) => sum + point.y,
            0
        );
        const weightedSum = this.data.highcharts_data.reduce((sum, point) => {
            const midpoint = (point.x + point.x2) / 2;
            return sum + midpoint * point.y;
        }, 0);
        return weightedSum / totalFrequency;
    }

    calculateStdDev() {
        const mean = this.calculateMean();
        const totalFrequency = this.data.highcharts_data.reduce(
            (sum, point) => sum + point.y,
            0
        );
        const variance =
            this.data.highcharts_data.reduce((sum, point) => {
                const midpoint = (point.x + point.x2) / 2;
                return sum + Math.pow(midpoint - mean, 2) * point.y;
            }, 0) / totalFrequency;
        return Math.sqrt(variance);
    }

    generateNormalCurve() {
        const mean = this.calculateMean();
        const stdDev = this.calculateStdDev();
        const points = [];
        const start = this.data.LSL;
        const end = this.data.USL;
        const step = (end - start) / 100;
        const totalFrequency = this.data.highcharts_data.reduce(
            (sum, point) => sum + point.y,
            0
        );
        const binWidth = this.data.ClassIntervalValue;

        for (let x = start; x <= end; x += step) {
            const exponent = -Math.pow(x - mean, 2) / (2 * Math.pow(stdDev, 2));
            const normalValue =
                (1 / (stdDev * Math.sqrt(2 * Math.PI))) * Math.exp(exponent);
            const scaledValue = normalValue * totalFrequency * binWidth;
            points.push([x, scaledValue]);
        }

        return points;
    }

    render() {
        const normalCurveData = this.generateNormalCurve();
        const mean = this.calculateMean();
        const stdDev = this.calculateStdDev();
        const target = (this.data.USL + this.data.LSL) / 2;

        const chart = Highcharts.chart(this.containerId, {
            chart: {
                type: "column",
                backgroundColor: "#f9fafb",
                height: 500,
                animation: true,
                zoomType: "xy",
            },
            title: {
                text: `📊 Histogram for ${this.data.parameter_name}`,
                style: { fontWeight: "600", fontSize: "18px", color: "#333" },
            },

            exporting: {
                enabled: true,
                buttons: {
                    contextButton: {
                        menuItems: [
                            "viewFullscreen",
                            "printChart",
                            "downloadPNG",
                            "downloadPDF",
                            "downloadCSV",
                            "separator",
                            {
                                text: "Toggle Normal Curve",
                                onclick: function () {
                                    const splineSeries = chart.series.find(
                                        (s) => s.name === "Normal Distribution"
                                    );
                                    splineSeries.setVisible(
                                        !splineSeries.visible
                                    );
                                },
                            },
                        ],
                    },
                },
            },
            xAxis: {
                title: {
                    text: "Measurement Value",
                    style: { fontWeight: "600" },
                },
                plotLines: [
                    {
                        color: "#FF4444",
                        width: 2,
                        value: this.data.USL,
                        dashStyle: "Dash",
                        label: {
                            text: "USL",
                            style: { color: "#FF4444", fontWeight: "bold" },
                        },
                        zIndex: 5,
                    },
                    {
                        color: "#FF4444",
                        width: 2,
                        value: this.data.LSL,
                        dashStyle: "Dash",
                        label: {
                            text: "LSL",
                            style: { color: "#FF4444", fontWeight: "bold" },
                        },
                        zIndex: 5,
                    },
                    {
                        color: "#4CAF50",
                        width: 2,
                        value: mean,
                        dashStyle: "Solid",
                        label: {
                            text: "Mean",
                            style: { color: "#4CAF50", fontWeight: "bold" },
                        },
                        zIndex: 5,
                    },
                    {
                        color: "#2196F3",
                        width: 2,
                        value: target,
                        dashStyle: "Dot",
                        label: {
                            text: "Target",
                            style: { color: "#2196F3", fontWeight: "bold" },
                        },
                        zIndex: 5,
                    },
                ],
                labels: {
                    formatter: function () {
                        return this.value.toFixed(3);
                    },
                },
            },
            yAxis: {
                title: { text: "Frequency", style: { fontWeight: "600" } },
                gridLineColor: "#ddd",
                min: 0,
            },
            tooltip: {
                shared: true,
                backgroundColor: "#fefefe",
                borderColor: "#ccc",
                borderRadius: 6,
                style: { fontSize: "13px" },
                formatter: function () {
                    const point =
                        this.points && this.points[0] && this.points[0].point;
                    if (point && point.x2 !== undefined) {
                        return `
                            <b>Range:</b> ${point.x.toFixed(
                                3
                            )} - ${point.x2.toFixed(3)}<br/>
                            <b>Frequency:</b> ${point.y}
                        `;
                    }
                    return `<b>Value:</b> ${this.x.toFixed(
                        3
                    )}<br/><b>Density:</b> ${this.y.toFixed(2)}`;
                },
            },
            plotOptions: {
                column: {
                    pointPadding: 0,
                    groupPadding: 0.05,
                    borderWidth: 1,
                    borderColor: "#999",
                    states: {
                        hover: { color: "#FFD54F" },
                    },
                    cursor: "pointer",
                    point: {
                        events: {
                            click: function () {
                                alert(
                                    `Range: ${this.x.toFixed(
                                        3
                                    )} - ${this.x2.toFixed(3)}\nFrequency: ${
                                        this.y
                                    }`
                                );
                            },
                        },
                    },
                },
                series: { animation: { duration: 800 } },
            },
            series: [
                {
                    name: "Frequency",
                    type: "column",
                    data: this.data.highcharts_data.map((point) => {
                        const isOutOfLimit =
                            point.x < this.data.LSL || point.x2 > this.data.USL;

                        // choose gradient based on limit
                        const gradientColor = isOutOfLimit
                            ? {
                                  linearGradient: {
                                      x1: 0,
                                      y1: 0,
                                      x2: 0,
                                      y2: 1,
                                  }, // vertical
                                  stops: [
                                      [0, "rgba(255, 180, 180, 1)"], // light red top
                                      [1, "rgba(255, 99, 132, 1)"], // deep red bottom
                                  ],
                              }
                            : {
                                  linearGradient: {
                                      x1: 0,
                                      y1: 0,
                                      x2: 0,
                                      y2: 1,
                                  }, // vertical
                                  stops: [
                                      [0, "rgba(67, 156, 228, 1)"], // light blue top
                                      [1, "rgba(36, 131, 210, 1)"], // darker blue bottom
                                  ],
                              };

                        return {
                            x: point.x,
                            x2: point.x2,
                            y: point.y,
                            color: gradientColor,
                        };
                    }),
                    tooltip: { valueDecimals: 3 },
                    pointRange: this.data.ClassIntervalValue,
                    zIndex: 2,
                },

                {
                    name: "Normal Distribution",
                    type: "spline",
                    data: normalCurveData,
                    color: "#FF9800",
                    lineWidth: 3,
                    marker: { enabled: false },
                    zIndex: 3,
                    dashStyle: "ShortDot",
                },
            ],
            accessibility: { enabled: false },
            credits: { enabled: false },
            legend: {
                enabled: true,
                align: "center",
                verticalAlign: "bottom",
                backgroundColor: "rgba(255,255,255,0.8)",
                itemStyle: { fontSize: "13px", fontWeight: "500" },
            },
            responsive: {
                rules: [
                    {
                        condition: { maxWidth: 700 },
                        chartOptions: {
                            chart: { height: 400 },
                            legend: {
                                align: "center",
                                verticalAlign: "bottom",
                            },
                        },
                    },
                ],
            },
        });

        return chart;
    }
}

document.addEventListener("DOMContentLoaded", function () {
    const results = JSON.parse(
        document.getElementById("histogram-data").textContent
    );

    if (!results.length) return;

    results.forEach((r, index) => {
        const chartData = {
            parameter_name: r.parameter_name,
            USL: Number(r.USL) || 0,
            LSL: Number(r.LSL) || 0,
            highcharts_data: r.highcharts_data,
            CP: Number(r.CP) || 0,
            CPK: Number(r.CPK) || 0,
            ClassIntervalValue: Number(r.ClassIntervalValue) || 0,
        };

        const chart = new HistogramChart(`chart-${index + 1}`, chartData);

        chart.render();
    });
});
