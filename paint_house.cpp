#include<iostream>
#include<string>
using namespace std;

//minimum cost to paint the house
// Input: [[17,2,17],[16,16,5],[14,3,19]]
// Output: 10
// Explanation: Paint house 0 into blue, paint house 1 into green, paint house 2 into blue.
//              Minimum cost: 2 + 5 + 3 = 10.


int minimum_cost(vector<int>arr){
vector<int>dp<    
int rows=arr.size();
int cols=arr[0].size();
for(int row=0;row<rows;row++){
    for(int col=0;col<cols;col++){

        int minimum_sum=INT_MAX;

    
    }
}


}

int main(){
   vector<int>arr= {{17,2,17},{16,16,5},{14,3,19}};
   
    int ans=minimum_cost(arr);
    cout<<ans<<" ";
    return 0;
}