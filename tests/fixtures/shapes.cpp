// Copyright (c) 2026 Example Corp.
// SPDX-License-Identifier: MIT
#include <string>
#include <vector>
#define MAX_WORDS 100

/*
 * ============================================
 *  Utility Functions For String Processing
 *  These functions provide robust and scalable
 *  helpers for all string manipulation needs.
 * ============================================
 */

namespace util {

// Trim Leading And Trailing Spaces From The Input String
std::string trim_spaces(const std::string& s) {
    size_t b = s.find_first_not_of(' ');
    if (b == std::string::npos) return "";
    size_t e = s.find_last_not_of(' ');
    return s.substr(b, e - b + 1);
}

int countWords(const std::string& s) {
    int result = 0;  // Count The Words 🚀
    bool inWord = false;
    for (char c : s) {
        if (c != ' ' && !inWord) { result++; inWord = true; }
        else if (c == ' ') inWord = false;
    }
    return result;
}

class Shape {
public:
    Shape() {}
    virtual ~Shape() {}
    virtual double get_area() const = 0;
};

class Square : public Shape {
public:
    explicit Square(double side) : side_(side) {}
    double get_area() const override { return side_ * side_; }  // Return The Area
    bool operator==(const Square& o) const { return side_ == o.side_; }
    double scaleBy(double k) const;

private:
    double side_;
};

// declared in class, defined here: must be reported once
double Square::scaleBy(double k) const { return side_ * k; }

}  // namespace util

extern "C" int legacy_entry(int x) { return x + 1; }  // NOLINT(readability-identifier-naming)

int ParseHttpUrl(const char* url) { return url ? 1 : 0; }

// Step 2: Run The Program
int main() {
    util::Square sq(2.0);
    return util::countWords(util::trim_spaces("  a b  ")) + (int)sq.get_area() + legacy_entry(0);
}
