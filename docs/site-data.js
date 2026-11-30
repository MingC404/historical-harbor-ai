/* Existing output rows, copied for display. No fitting or research recomputation. */
window.HARBOR_DATA = {
  "points": [
    {
      "id": "C01-A",
      "sourcePixel": [
        3583,
        2476
      ],
      "target": [
        "-8241269.9",
        "4954796.0"
      ],
      "uncertainty": "80-150",
      "historical": {
        "src": "assets/C01-historical.jpg",
        "x": 35.92307692307693,
        "y": 42.53846153846153
      },
      "modern": {
        "src": "assets/C01-modern.jpg",
        "x": 37.17447916666667,
        "y": 67.7734375
      }
    },
    {
      "id": "C02-R",
      "sourcePixel": [
        3960,
        2480
      ],
      "target": [
        "-8237780.7",
        "4954738.6"
      ],
      "uncertainty": "50-100",
      "historical": {
        "src": "assets/C02-historical.jpg",
        "x": 40.07692307692308,
        "y": 43.15384615384615
      },
      "modern": {
        "src": "assets/C02-modern.jpg",
        "x": 31.315104166666668,
        "y": 46.94010416666667
      }
    },
    {
      "id": "C03-R",
      "sourcePixel": [
        2745,
        2782
      ],
      "target": [
        "-8248719.5",
        "4952646.8"
      ],
      "uncertainty": "50-100",
      "historical": {
        "src": "assets/C03-historical.jpg",
        "x": 53.15384615384615,
        "y": 51.153846153846146
      },
      "modern": {
        "src": "assets/C03-modern.jpg",
        "x": 46.15885416666667,
        "y": 36.39322916666667
      }
    },
    {
      "id": "K02-A",
      "sourcePixel": [
        2444,
        3001
      ],
      "target": [
        "-8250967.8",
        "4949972.1"
      ],
      "uncertainty": "40-80",
      "historical": {
        "src": "assets/K02-historical.jpg",
        "x": 45.30769230769231,
        "y": 23.307692307692307
      },
      "modern": {
        "src": "assets/K02-modern.jpg",
        "x": 55.924479166666664,
        "y": 52.9296875
      }
    }
  ],
  "diagnostics": {
    "loocvRmse": 820.7897722765787,
    "maxError": 1141.2092545856276,
    "fortSpread": 659.5925770897742,
    "trainingRmse": 170.01270486582274
  },
  "folds": [
    {
      "held_out": "C01-A",
      "training_ids": "C02-R|C03-R|K02-A",
      "geometry_status": "caution",
      "observed_e_32618": "581840.7640554318",
      "observed_n_32618": "4495770.864634015",
      "observed_lon_4326": "-74.03258711724159",
      "observed_lat_4326": "40.608705401086134",
      "observed_x_3857": "-8241269.899999999",
      "observed_y_3857": "4954795.999999998",
      "predicted_e_32618": "581669.9829106779",
      "predicted_n_32618": "4496341.176333341",
      "predicted_lon_4326": "-74.03453165196915",
      "predicted_lat_4326": "40.613859411621576",
      "predicted_x_3857": "-8241486.3646157",
      "predicted_y_3857": "4955551.775550846",
      "error_e_grid_m": "-170.7811447539134",
      "error_n_grid_m": "570.3116993261501",
      "error_direction": "N",
      "bearing_observed_to_predicted_deg": "343.95929716264186",
      "error_ground_geodesic_m": "595.5224274176024",
      "error_utm_grid_m": "595.3332124043965",
      "held_out_inside_source_triangle": "False",
      "barycentric_weights": "0.521831456249|1.15582562235|-0.677657078598",
      "barycentric_l2_amplification": "1.4378664938662353",
      "maximum_training_residual_grid_m": "9.385703304198744e-10"
    },
    {
      "held_out": "C02-R",
      "training_ids": "C01-A|C03-R|K02-A",
      "geometry_status": "unstable",
      "observed_e_32618": "584492.9252394179",
      "observed_n_32618": "4495757.028074579",
      "observed_lon_4326": "-74.00124310034809",
      "observed_lat_4326": "40.60831394560695",
      "observed_x_3857": "-8237780.699999999",
      "observed_y_3857": "4954738.599999999",
      "predicted_e_32618": "584820.1978534181",
      "predicted_n_32618": "4494664.124048774",
      "predicted_lon_4326": "-73.99752220504054",
      "predicted_lat_4326": "40.59843612145258",
      "predicted_x_3857": "-8237366.491829067",
      "predicted_y_3857": "4953290.303628381",
      "error_e_grid_m": "327.2726140001323",
      "error_n_grid_m": "-1092.9040258051828",
      "error_direction": "S",
      "bearing_observed_to_predicted_deg": "163.97959884775364",
      "error_ground_geodesic_m": "1141.2092545856276",
      "error_utm_grid_m": "1140.8534408484095",
      "held_out_inside_source_triangle": "False",
      "barycentric_weights": "1.91632755754|-2.21494049182|1.29861293428",
      "barycentric_l2_amplification": "3.2038520944563964",
      "maximum_training_residual_grid_m": "1.1641532182693481e-10"
    },
    {
      "held_out": "C03-R",
      "training_ids": "C01-A|C02-R|K02-A",
      "geometry_status": "caution",
      "observed_e_32618": "576195.9894783396",
      "observed_n_32618": "4494083.625997513",
      "observed_lon_4326": "-74.09950801264738",
      "observed_lat_4326": "40.59404676153258",
      "observed_x_3857": "-8248719.5",
      "observed_y_3857": "4952646.799999998",
      "predicted_e_32618": "576343.746321112",
      "predicted_n_32618": "4493590.202345799",
      "predicted_lon_4326": "-74.09782175481564",
      "predicted_lat_4326": "40.58958849451433",
      "predicted_x_3857": "-8248531.786636826",
      "predicted_y_3857": "4951993.237465806",
      "error_e_grid_m": "147.75684277247638",
      "error_n_grid_m": "-493.4236517138779",
      "error_direction": "S",
      "bearing_observed_to_predicted_deg": "163.91549793800525",
      "error_ground_geodesic_m": "515.2410294030572",
      "error_utm_grid_m": "515.0718247552943",
      "held_out_inside_source_triangle": "False",
      "barycentric_weights": "0.865182412177|-0.451479398067|0.58629698589",
      "barycentric_l2_amplification": "1.138471962273545",
      "maximum_training_residual_grid_m": "9.313225746154785e-10"
    },
    {
      "held_out": "K02-A",
      "training_ids": "C01-A|C02-R|C03-R",
      "geometry_status": "caution",
      "observed_e_32618": "574507.2424735837",
      "observed_n_32618": "4492040.828044414",
      "observed_lon_4326": "-74.11970483518022",
      "observed_lat_4326": "40.57579945470005",
      "observed_x_3857": "-8250967.799999999",
      "observed_y_3857": "4949972.099999998",
      "predicted_e_32618": "574255.2254134106",
      "predicted_n_32618": "4492882.4214068055",
      "predicted_lon_4326": "-74.12258300845096",
      "predicted_lat_4326": "40.58340304241074",
      "predicted_x_3857": "-8251288.196782912",
      "predicted_y_3857": "4951086.549275262",
      "error_e_grid_m": "-252.01706017309334",
      "error_n_grid_m": "841.5933623919263",
      "error_direction": "N",
      "bearing_observed_to_predicted_deg": "343.902211928228",
      "error_ground_geodesic_m": "878.8086016908301",
      "error_utm_grid_m": "878.5169242766111",
      "held_out_inside_source_triangle": "False",
      "barycentric_weights": "-1.47567262496|0.770052394831|1.70562023013",
      "barycentric_l2_amplification": "2.3832185708182116",
      "maximum_training_residual_grid_m": "9.385703304198744e-10"
    }
  ],
  "fortPredictions": [
    {
      "model": "leave_out_C01-A",
      "pixel_x": "3515.0",
      "pixel_y": "2485.0",
      "geometry_status": "caution",
      "predicted_e_32618": "581185.5300334892",
      "predicted_n_32618": "4496336.757215291",
      "predicted_lon_4326": "-74.04025845460262",
      "predicted_lat_4326": "40.6138673347058",
      "predicted_x_3857": "-8242123.869368732",
      "predicted_y_3857": "4955552.9374236455",
      "inside_training_source_triangle": "False",
      "barycentric_l2_amplification": "1.5426971822702726",
      "distance_to_all4_prediction_ground_m": "429.44920822602774"
    },
    {
      "model": "leave_out_C02-R",
      "pixel_x": "3515.0",
      "pixel_y": "2485.0",
      "geometry_status": "unstable",
      "predicted_e_32618": "581333.5511943614",
      "predicted_n_32618": "4495842.450891753",
      "predicted_lon_4326": "-74.03857266770623",
      "predicted_lat_4326": "40.60940027977642",
      "predicted_x_3857": "-8241936.20842984",
      "predicted_y_3857": "4954897.892458109",
      "inside_training_source_triangle": "False",
      "barycentric_l2_amplification": "0.9218346630427258",
      "distance_to_all4_prediction_ground_m": "86.70852621275093"
    },
    {
      "model": "leave_out_C03-R",
      "pixel_x": "3515.0",
      "pixel_y": "2485.0",
      "geometry_status": "caution",
      "predicted_e_32618": "581374.684736539",
      "predicted_n_32618": "4495705.088301917",
      "predicted_lon_4326": "-74.03810424396985",
      "predicted_lat_4326": "40.60815892711599",
      "predicted_x_3857": "-8241884.06373803",
      "predicted_y_3857": "4954715.869381897",
      "inside_training_source_triangle": "False",
      "barycentric_l2_amplification": "1.1148407908805513",
      "distance_to_all4_prediction_ground_m": "230.14336886435973"
    },
    {
      "model": "leave_out_K02-A",
      "pixel_x": "3515.0",
      "pixel_y": "2485.0",
      "geometry_status": "caution",
      "predicted_e_32618": "581370.1231108776",
      "predicted_n_32618": "4495720.321532062",
      "predicted_lon_4326": "-74.03815619036932",
      "predicted_lat_4326": "40.608296590682976",
      "predicted_x_3857": "-8241889.846384768",
      "predicted_y_3857": "4954736.055216129",
      "inside_training_source_triangle": "False",
      "barycentric_l2_amplification": "1.0870747403063044",
      "distance_to_all4_prediction_ground_m": "214.23673888955094"
    },
    {
      "model": "all_4_least_squares",
      "pixel_x": "3515.0",
      "pixel_y": "2485.0",
      "geometry_status": "see_training_geometry_table",
      "predicted_e_32618": "581308.6853492253",
      "predicted_n_32618": "4495925.488644046",
      "predicted_lon_4326": "-74.03885584511146",
      "predicted_lat_4326": "40.610150695182945",
      "predicted_x_3857": "-8241967.731594394",
      "predicted_y_3857": "4955007.929646318",
      "inside_training_source_triangle": "not_applicable_four_points",
      "barycentric_l2_amplification": "",
      "distance_to_all4_prediction_ground_m": "0.0"
    }
  ],
  "missingAssets": []
};
