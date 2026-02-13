#include <iostream>
#include <vector>
using namespace std;
using Vector = vector<double>;

Vector addVector(Vector a, Vector b) {
    if (a.size() != b.size()) {
        cout << "Vector size mismatch\n";
        return {};
    }
    Vector result(a.size());
    for (int i = 0; i < a.size(); i++)
        result[i] = a[i] + b[i];
    return result;
}

Vector subtractVector(Vector a, Vector b) {
    if (a.size() != b.size()) {
        cout << "Vector size mismatch\n";
        return {};
    }
    Vector result(a.size());
    for (int i = 0; i < a.size(); i++)
        result[i] = a[i] - b[i];
    return result;
}

Vector scalarMultiply(Vector v, double scalar) {
    Vector result(v.size());
    for (int i = 0; i < v.size(); i++)
        result[i] = v[i] * scalar;
    return result;
}

double dotProduct(Vector a, Vector b) {
    if (a.size() != b.size()) {
        cout << "Vector size mismatch\n";
        return 0;
    }
    double result = 0;
    for (int i = 0; i < a.size(); i++)
        result += a[i] * b[i];
    return result;
}
using Matrix = vector<vector<double>>;

Matrix addMatrix(Matrix A, Matrix B) {
    if (A.size() != B.size() || A[0].size() != B[0].size()) {
        cout << "Matrix size mismatch\n";
        return {};
    }
    Matrix result(A.size(), Vector(A[0].size()));
    for (int i = 0; i < A.size(); i++)
        for (int j = 0; j < A[0].size(); j++)
            result[i][j] = A[i][j] + B[i][j];
    return result;
}

Matrix subtractMatrix(Matrix A, Matrix B) {
    if (A.size() != B.size() || A[0].size() != B[0].size()) {
        cout << "Matrix size mismatch\n";
        return {};
    }
    Matrix result(A.size(), Vector(A[0].size()));
    for (int i = 0; i < A.size(); i++)
        for (int j = 0; j < A[0].size(); j++)
            result[i][j] = A[i][j] - B[i][j];
    return result;
}

Matrix multiplyMatrix(Matrix A, Matrix B) {
    if (A[0].size() != B.size()) {
        cout << "Matrix size mismatch\n";
        return {};
    }
    Matrix result(A.size(), Vector(B[0].size(), 0));
    for (int i = 0; i < A.size(); i++)
        for (int j = 0; j < B[0].size(); j++)
            for (int k = 0; k < B.size(); k++)
                result[i][j] += A[i][k] * B[k][j];
    return result;
}
void printVector(Vector v) {
    if (v.empty()) return;
    for (int i = 0; i < v.size(); i++)
        cout << v[i] << " ";
    cout << endl;
}

void printMatrix(Matrix m) {
    if (m.empty()) return;
    for (int i = 0; i < m.size(); i++) {
        for (int j = 0; j < m[i].size(); j++)
            cout << m[i][j] << " ";
        cout << endl;
    }
}
int main() {
    Vector v1 = {1, 2, 3};
    Vector v2 = {4, 5, 6};

    cout << "v1 + v2: ";
    printVector(addVector(v1, v2));

    cout << "v1 - v2: ";
    printVector(subtractVector(v1, v2));

    cout << "v1 * 2: ";
    printVector(scalarMultiply(v1, 2));

    cout << "v1 . v2: ";
    cout << dotProduct(v1, v2) << endl << endl;

    Matrix A = {
        {1, 2},
        {3, 4}
    };

    Matrix B = {
        {5, 6},
        {7, 8}
    };

    cout << "A + B:\n";
    printMatrix(addMatrix(A, B));

    cout << "\nA - B:\n";
    printMatrix(subtractMatrix(A, B));

    cout << "\nA * B:\n";
    printMatrix(multiplyMatrix(A, B));

    return 0;
}
