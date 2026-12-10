import resolve from '@rollup/plugin-node-resolve';
import terser from '@rollup/plugin-terser';
import typescript from '@rollup/plugin-typescript';

export default {
  input: 'src/seerr-request-card.ts',
  output: {
    file: '../dist/seerr-request-card.js',
    format: 'es',
    sourcemap: false,
    banner: '/* Seerr Request Card */',
  },
  plugins: [resolve(), typescript({ tsconfig: './tsconfig.json' }), terser()],
};
