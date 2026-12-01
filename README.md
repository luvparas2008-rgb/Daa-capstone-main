# Smart Medicine Delivery and Route Optimization

This project plans a medicine delivery trip from a pharmacy. It sorts orders by urgency, selects the most valuable load that fits the vehicle, and finds a delivery route.

## Algorithms

- Merge Sort: arrange orders by deadline (hours), then by priority.
- 0/1 Knapsack (DP): select orders with the highest total priority within the vehicle capacity.
- Dijkstra: find shortest distances between locations.
- Nearest-neighbor TSP: plan a round trip starting and ending at the Pharmacy.

## How to run

```bash
python -m pip install -r requirements.txt
python medicine_delivery.py
```

Choose option 3 to generate a delivery plan or option 4 to test performance. Choose 5 to exit.

## Sample result

- Selected orders: M1, M4, M7 and M6
- Total weight: 12 kg (capacity 12 kg)
- Total priority: 32
- Delivery distance: 31 km

## Testing

The program tests 10, 50, 100, 200 and 500 orders and saves median execution times from three runs in `runtime_results.csv` and `runtime_comparison.png`. Times vary by computer.

## Limitations

Roads are undirected with positive distances. Deadlines are used for sorting only. Nearest-neighbor is an approximation, so the route may not be globally optimal.
