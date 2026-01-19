$(".counting").each(function () {
	var $this = $(this),
		countTo = $this.attr("data-count");

	$({ countNum: $this.text() }).animate(
		{
			countNum: countTo,
		},

		{
			duration: 1300,
			easing: "linear",
			step: function () {
				$this.text(Math.floor(this.countNum));
			},
			complete: function () {
				$this.text(this.countNum);
			},
		}
	);
});

$(".filter-btn").click(function () {
	// Remove 'active' and custom color class from all buttons
	$(".filter-btn").removeClass(
		"active btn-success btn-danger btn-warning btn-info"
	);

	// Add 'active' and a custom color class to the clicked button
	$(this).addClass("active btn-success"); // Customize the color (e.g., btn-success)

	// Get the selected filter type based on the clicked button
	const activeButton = $(this).attr("id");
	let filterValue = "";
	if (activeButton === "allBtn") {
		filterValue = "all";
	} else if (activeButton === "dailyBtn") {
		filterValue = "daily";
	} else if (activeButton === "weeklyBtn") {
		filterValue = "weekly";
	} else if (activeButton === "monthlyBtn") {
		filterValue = "monthly";
	}

	// Send AJAX request when a button is clicked
	$.post(
		"{% url 'dashboard' %}",
		{
			part_id: "{{ part.pk }}",
			filter_type: filterValue,
			csrfmiddlewaretoken: $('input[name="csrfmiddlewaretoken"]').val(),
		},
		function (response) {
			// Update the page with the response
			$("#activeFilter").html(`Active Filter: ${filterValue}`);
			$("#dashboard-data").html(response);
		}
	);
});

 Highcharts.chart('chart-container', {
        chart: {
            type: 'pie',
            styledMode: false,
        },
        title: {
            text: 'Count Analysis (OK vs. Not OK)',
            style: {
                fontSize: '18px',
                fontFamily: '',
                fontWeight: 'bold',
            }
        },
        series: [{
            name: 'Scans',
            data: [
                {
                    name: 'OK Count',
                    y: {{ ok_count }},
            color: {
            linearGradient: { x1: 0, y1: 0, x2: 1, y2: 1 },
            stops: [
                [0, '#00FF00'], // Light Green
                [1, '#004d00']  // Dark Green
            ]
        }
                },
        {
            name: 'Not OK Count',
            y: {{ not_ok_count }},
        color: {
        linearGradient: { x1: 0, y1: 0, x2: 1, y2: 1 },
        stops: [
            [0, '#FF5733'], // Light Red
            [1, '#8B0000']  // Dark Red
        ]
    }
                }
            ],
        colorByPoint: true,
        showInLegend: true // Enables the legend
        }],
        tooltip: {
        pointFormat: '<b>{point.y}</b> scans',
        backgroundColor: 'rgba(255, 255, 255, 0.8)',
        borderColor: '#666',
        borderRadius: 10,
        borderWidth: 1,
        shadow: true,
        style: {
            fontFamily: 'Arial, sans-serif',
            fontSize: '14px'
        }
    },
        plotOptions: {
        pie: {
            allowPointSelect: true,
            cursor: 'pointer',
            dataLabels: {
                enabled: true, // Enable data labels
                format: '{point.y}', // Show only values
                distance: -30, // Position the labels inside the slices
                style: {
                    fontWeight: 'bold',
                    color: 'white', // White for readability
                    fontFamily: 'Arial, sans-serif',
                    fontSize: '14px'
                }
            },
            states: {
                hover: {
                    halo: {
                        size: 10,
                        opacity: 0.25
                    },
                    brightness: 0.2
                }
            }
        }
    },
        legend: {
        align: 'center',
        verticalAlign: 'bottom',
        layout: 'horizontal',
        itemStyle: {
            fontWeight: 'bold',
            fontFamily: 'Arial, sans-serif',
            fontSize: '20px'
        }
    },
        responsive: {
        rules: [{
            condition: {
                maxWidth: 600
            },
            chartOptions: {
                legend: {
                    itemStyle: {
                        fontSize: '10px' // Smaller font size for small screens
                    }
                },
                plotOptions: {
                    pie: {
                        dataLabels: {
                            style: {
                                fontSize: '10px' // Adjust label size for small screens
                            }
                        }
                    }
                }
            }
        }]
    },
        accessibility: {
        enabled: false
    },
        credits: {
        enabled: false
    }
    });