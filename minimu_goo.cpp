#include <iostream>
#include <vector>
using namespace std;

int getMinReplacement(vector<int>& arr) {
    int n = arr.size();
    if (n == 1) return 0;
    
    int replacements = 0;
    for (int i = 0; i < n; ) {
        int current = arr[i];
        int count = 1;
        int j = i + 1;
        
        // Count consecutive duplicates
        while (j < n && arr[j] == current) {
            count++;
            j++;
        }
        
        // Replace every third element in sequences of 3 or more
        replacements += count / 3;
        
        i = j;
    }
    
    return replacements;
}

int main() {
    int n;
    cin >> n; // Read array size
    
    vector<int> arr(n);
    for (int i = 0; i < n; i++) {
        cin >> arr[i]; // Read array elements
    }
    
    int result = getMinReplacement(arr);
    cout << result << endl;
    
    return 0;
}