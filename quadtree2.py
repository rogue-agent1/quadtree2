#!/usr/bin/env python3
"""quadtree2 - Quadtree spatial partitioning for 2D point queries."""
import sys

class Rect:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h
    def contains(self, px, py):
        return self.x <= px < self.x+self.w and self.y <= py < self.y+self.h
    def intersects(self, other):
        return not (self.x+self.w <= other.x or other.x+other.w <= self.x or
                    self.y+self.h <= other.y or other.y+other.h <= self.y)

class QuadTree:
    def __init__(self, boundary, capacity=4):
        self.boundary = boundary
        self.capacity = capacity
        self.points = []
        self.children = None
    def insert(self, x, y, data=None):
        if not self.boundary.contains(x, y): return False
        if len(self.points) < self.capacity and self.children is None:
            self.points.append((x, y, data))
            return True
        if self.children is None: self._subdivide()
        for child in self.children:
            if child.insert(x, y, data): return True
        return False
    def _subdivide(self):
        b = self.boundary
        hw, hh = b.w/2, b.h/2
        self.children = [
            QuadTree(Rect(b.x, b.y, hw, hh), self.capacity),
            QuadTree(Rect(b.x+hw, b.y, hw, hh), self.capacity),
            QuadTree(Rect(b.x, b.y+hh, hw, hh), self.capacity),
            QuadTree(Rect(b.x+hw, b.y+hh, hw, hh), self.capacity),
        ]
        for px, py, d in self.points:
            for c in self.children: c.insert(px, py, d)
        self.points = []
    def query(self, rect):
        results = []
        if not self.boundary.intersects(rect): return results
        for px, py, d in self.points:
            if rect.contains(px, py):
                results.append((px, py, d))
        if self.children:
            for c in self.children:
                results.extend(c.query(rect))
        return results
    def count(self):
        n = len(self.points)
        if self.children:
            for c in self.children: n += c.count()
        return n

def test():
    qt = QuadTree(Rect(0, 0, 100, 100), capacity=2)
    for i in range(20):
        qt.insert(i*5, i*3, f"p{i}")
    assert qt.count() == 20
    r = qt.query(Rect(0, 0, 25, 25))
    assert len(r) > 0
    assert all(0 <= x < 25 and 0 <= y < 25 for x, y, _ in r)
    r2 = qt.query(Rect(200, 200, 10, 10))
    assert len(r2) == 0
    print("quadtree2: all tests passed")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("Usage: quadtree2.py --test")
