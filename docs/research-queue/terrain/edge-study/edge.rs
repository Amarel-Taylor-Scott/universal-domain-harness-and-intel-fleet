// Pure standard-library Rust. Native heights are in decimetres. Arithmetic uses 1/40 m.
use std::fs;
const N: usize = 513;
fn stitch(v: &[i32], k: usize) -> Vec<i32> {
    assert!([2, 4].contains(&k) && v.len() >= k + 1 && (v.len() - 1) % k == 0);
    let mut dst = v.to_owned();
    for x in (0..v.len() - 1).step_by(k) {
        for j in 1..k {
            let weighted = (k - j) as i32 * v[x] + j as i32 * v[x + k];
            assert_eq!(weighted % (k as i32), 0);
            dst[x + j] = weighted / k as i32;
        }
    }
    dst
}
fn coarse(v: &[i32], i: usize, k: usize) -> i32 {
    if i == v.len() - 1 {
        return v[i];
    }
    let first = (i / k) * k;
    let slope = (v[first + k] - v[first]) / k as i32;
    v[first] + slope * (i - first) as i32
}
fn main() {
    let path = std::env::args()
        .nth(1)
        .unwrap_or_else(|| "region.u16".into());
    let bytes = fs::read(path).expect("A 513 by 513 decimetre region file is required");
    assert_eq!(bytes.len(), N * N * 2);
    let h: Vec<i32> = bytes
        .chunks_exact(2)
        .map(|p| u16::from_le_bytes([p[0], p[1]]) as i32 * 4)
        .collect();
    let mut profiles = vec![
        ("north", (0..N).map(|i| h[i]).collect::<Vec<_>>()),
        ("south", (0..N).map(|i| h[(N - 1) * N + i]).collect()),
        ("west", (0..N).map(|i| h[i * N]).collect()),
        ("east", (0..N).map(|i| h[i * N + N - 1]).collect()),
    ];
    profiles.push(("affine", (0..N).map(|i| 40000 + i as i32 * 4).collect()));
    profiles.push((
        "saw",
        (0..N).map(|i| 40000 + 4 * ((i as i32 * 7) % 19)).collect(),
    ));
    println!("edge,stride,order,rule,nonzero,gap_max_m,gap_mean_m,max_move_m");
    for (name, v) in profiles {
        for k in [2usize, 4] {
            let direct = stitch(&v, k);
            for reverse in [false, true] {
                let mut source = v.clone();
                if reverse {
                    source.reverse();
                }
                let mut output = stitch(&source, k);
                if reverse {
                    output.reverse();
                }
                assert_eq!(output, direct);
                let rounded: Vec<i32> = output.iter().map(|x| (x + 2) / 4 * 4).collect();
                for (method, row) in [("as_is", &v), ("exact", &output), ("rounded", &rounded)] {
                    let (mut misses, mut total, mut max_gap, mut max_move) = (0, 0, 0, 0);
                    for (i, x) in row.iter().enumerate() {
                        let d = (x - coarse(&v, i, k)).abs();
                        if i % k == 0 {
                            assert_eq!(*x, v[i]);
                        }
                        if d > 0 {
                            misses += 1;
                        }
                        total += d;
                        max_gap = max_gap.max(d);
                        max_move = max_move.max((x - v[i]).abs());
                    }
                    if method == "exact" || name == "affine" {
                        assert_eq!(misses, 0);
                    }
                    if method == "rounded" {
                        assert!(max_gap <= 2);
                    }
                    if method == "as_is" && name == "saw" {
                        assert!(misses > 0);
                    }
                    let order = if reverse { "reverse" } else { "forward" };
                    println!(
                        "{name},{k},{order},{method},{misses},{:.3},{:.6},{:.3}",
                        max_gap as f64 / 40.0,
                        total as f64 / 40.0 / N as f64,
                        max_move as f64 / 40.0
                    );
                }
            }
        }
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn midpoint() {
        assert_eq!(stitch(&[8, 444, 12], 2), [8, 10, 12]);
    }
    #[test]
    fn quarter() {
        assert_eq!(stitch(&[8, 444, 20, 44, 12], 4), [8, 9, 10, 11, 12]);
    }
    #[test]
    fn descending() {
        assert_eq!(stitch(&[44, 8, 80, 40, 16], 4), [44, 37, 30, 23, 16]);
    }
    #[test]
    #[should_panic]
    fn rejects_partial_pair() {
        stitch(&[0, 4, 8, 12], 2);
    }
    #[test]
    fn same_shared_samples() {
        let a = [20, 40, 44, 16, 8];
        let b = stitch(&a, 2);
        for i in [0, 2, 4] {
            assert_eq!(a[i], b[i]);
        }
    }
}
