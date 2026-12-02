import pytest
import pandas as pd

from operations_efficiency_dashboard import generate_data, validate_data, NUMERIC


@pytest.mark.parametrize('column', NUMERIC)
@pytest.mark.parametrize('imaginary', [0, 2])
def test_complex_counts_are_not_silently_reduced_to_real_parts(column, imaginary):
    frame = generate_data(days=1)
    frame[column] = frame[column].astype(complex)
    frame.loc[0, column] = complex(10, imaginary)
    original = frame.copy(deep=True)
    with pytest.raises(ValueError, match='real whole numbers'):
        validate_data(frame)
    pd.testing.assert_frame_equal(frame, original)
