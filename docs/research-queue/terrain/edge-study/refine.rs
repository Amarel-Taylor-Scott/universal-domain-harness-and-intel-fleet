// Additional samples on an edge that differs too much from its original profile.
use std::{env, fs};
fn deviation(source: &[i32], a: usize, b: usize) -> i32 {
    (a..=b)
        .map(|x| {
            let offset = (source[b] - source[a]) * (x - a) as i32;
            assert_eq!(offset % (b - a) as i32, 0);
            (source[a] + offset / (b - a) as i32 - source[x]).abs()
        })
        .max()
        .unwrap()
}
fn bisect(source: &[i32], a: usize, b: usize, limit: i32, out: &mut Vec<usize>) {
    if b == a + 1 || deviation(source, a, b) <= limit {
        out.push(b);
        return;
    }
    let m = (a + b) / 2;
    bisect(source, a, m, limit, out);
    bisect(source, m, b, limit, out);
}
fn simplify(z: &[i32], stride: usize, limit: i32) -> Vec<usize> {
    assert!(limit >= 0 && stride.is_power_of_two() && stride <= 4 && (z.len() - 1) % stride == 0);
    let mut knots = vec![0];
    for a in (0..z.len() - 1).step_by(stride) {
        bisect(z, a, a + stride, limit, &mut knots);
    }
    assert!(knots
        .windows(2)
        .all(|w| w[1] > w[0] && deviation(z, w[0], w[1]) <= limit));
    assert!((0..z.len())
        .step_by(stride)
        .all(|i| knots.binary_search(&i).is_ok()));
    knots
}
fn main() {
    let input = env::args().nth(1).unwrap_or_else(|| "region.u16".into());
    let b = fs::read(input).unwrap();
    assert_eq!(b.len(), 513 * 513 * 2);
    let h: Vec<i32> = b
        .chunks_exact(2)
        .map(|v| u16::from_le_bytes([v[0], v[1]]) as i32 * 4)
        .collect();
    println!("edge,stride,limit_m,original,refined,added,worst_m,indices");
    for (name, origin, step) in [
        ("north", 0, 1),
        ("south", 512 * 513, 1),
        ("west", 0, 513),
        ("east", 512, 513),
    ] {
        let z: Vec<i32> = (0..513).map(|i| h[origin + i * step]).collect();
        let rev: Vec<i32> = z.iter().copied().rev().collect();
        for stride in [2, 4] {
            let mut previous = 0;
            for cap in [12, 1] {
                let s = simplify(&z, stride, cap * 40);
                let r = simplify(&rev, stride, cap * 40);
                assert!(
                    s.iter().zip(r.iter().rev()).all(|(&a, &b)| a + b == 512) && s.len() == r.len()
                );
                assert!(s.len() >= previous);
                previous = s.len();
                let worst = s
                    .windows(2)
                    .map(|w| deviation(&z, w[0], w[1]))
                    .max()
                    .unwrap();
                let base = 512 / stride + 1;
                let list = s.iter().map(usize::to_string).collect::<Vec<_>>().join(" ");
                println!(
                    "{name},{stride},{cap},{base},{},{},{:.3},{}",
                    s.len(),
                    s.len() - base,
                    worst as f64 / 40.,
                    list
                );
            }
        }
    }
}
#[cfg(test)]
mod test {
    use super::*;
    #[test]
    fn noncentral_peak() {
        assert_eq!(simplify(&[0, 600, 0, 0, 0], 4, 480), [0, 1, 2, 4]);
    }
    #[test]
    fn all_flat() {
        assert_eq!(simplify(&[4, 4, 4, 4, 4], 4, 0), [0, 4]);
    }
    #[test]
    fn threshold_equal() {
        assert_eq!(simplify(&[0, 480, 0], 2, 480), [0, 2]);
    }
}
