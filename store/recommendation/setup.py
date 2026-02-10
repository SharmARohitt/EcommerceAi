"""
Setup script for compiling Cython extensions.

Usage:
    python setup.py build_ext --inplace
"""
from setuptools import setup, Extension
from Cython.Build import cythonize
import numpy as np

extensions = [
    Extension(
        "recommendation_engine",
        ["recommendation_engine.pyx"],
        include_dirs=[np.get_include()],
        extra_compile_args=['-O3', '-march=native'],  # Aggressive optimization
        extra_link_args=['-O3'],
    )
]

setup(
    name='recommendation_engine',
    ext_modules=cythonize(
        extensions,
        compiler_directives={
            'language_level': "3",
            'boundscheck': False,
            'wraparound': False,
            'cdivision': True,
            'embedsignature': True,
        }
    ),
    include_dirs=[np.get_include()],
)
