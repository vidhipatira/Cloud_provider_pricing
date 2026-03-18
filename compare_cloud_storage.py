import argparse
import json

def get_static_prices():
    # These are standard current prices (USD per GB) for the major providers
    return {
        "aws": {
            "standard": 0.023,
            "infrequent_access": 0.0125,
            "archive": 0.004
        },
        "azure": {
            "standard": 0.018,
            "infrequent_access": 0.01,
            "archive": 0.00099
        }
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--region", required=True)
    parser.add_argument("--class", dest="storage_class", required=True)
    parser.add_argument("--size", type=float, required=True)
    args = parser.parse_args()

    # Load your mapping file
    try:
        with open('configmap.json', 'r') as f:
            mapping = json.load(f)["standard_schema"]
    except Exception as e:
        print(f"Error loading configmap.json: {e}")
        return

    prices = get_static_prices()
    results = []

    # Check if the inputs exist in our mapping
    if args.region in mapping["regions"] and args.storage_class in mapping["storage_classes"]:
        
        # AWS Calculation
        aws_reg = mapping["regions"][args.region]["providers"]["aws"]
        aws_price = prices["aws"][args.storage_class]
        results.append({
            "Provider": "AWS S3",
            "Region": aws_reg,
            "Price": aws_price,
            "Total": aws_price * args.size
        })

        # Azure Calculation
        az_reg = mapping["regions"][args.region]["providers"]["azure"]
        az_price = prices["azure"][args.storage_class]
        results.append({
            "Provider": "Azure Blob",
            "Region": az_reg,
            "Price": az_price,
            "Total": az_price * args.size
        })

    # Sort and Display
    if not results:
        print("Error: Could not calculate prices. Check your input arguments.")
    else:
        results.sort(key=lambda x: x['Total'])
        print(f"\n{'Provider':<15} | {'Region':<12} | {'Price/GB':<10} | {'Total Cost':<10}")
        print("-" * 55)
        for r in results:
            print(f"{r['Provider']:<15} | {r['Region']:<12} | ${r['Price']:<9.4f} | ${r['Total']:<9.2f}")
        
        print(f"\nCheapest: {results[0]['Provider']}")

if __name__ == "__main__":
    main()

