import io, re
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
import pandas as pd
from .serializers import FileProcessSerializer

INDIAN_MOBILE_RE = re.compile(r'^[6-9]\d{9}$')

class ProcessPhoneFileView(APIView):
    def post(self, request, *args, **kwargs):
        serializer = FileProcessSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        upload = serializer.validated_data['file']
        column = serializer.validated_data.get('column') or 'phone'
        try:
            upload_bytes = upload.read()
            df = None
            try:
                df = pd.read_excel(io.BytesIO(upload_bytes), engine='openpyxl')
            except Exception:
                try:
                    df = pd.read_csv(io.BytesIO(upload_bytes))
                except Exception:
                    text = upload_bytes.decode('utf-8', errors='ignore')
                    df = pd.read_csv(io.StringIO(text))
        except Exception as e:
            return Response({'error': f'Could not read uploaded file: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)

        # locate column
        series = None
        if isinstance(column, str) and column.isdigit():
            col_idx = int(column)
            if col_idx < 0 or col_idx >= df.shape[1]:
                return Response({'error': 'column index out of range'}, status=status.HTTP_400_BAD_REQUEST)
            series = df.iloc[:, col_idx]
        else:
            # try exact or case-insensitive match
            if column in df.columns:
                series = df[column]
            else:
                matches = [c for c in df.columns if str(c).lower() == str(column).lower()]
                if matches:
                    series = df[matches[0]]
                else:
                    return Response({'error': f"Column '{column}' not found. Available columns: {list(df.columns)}"}, status=status.HTTP_400_BAD_REQUEST)

        cleaned = series.fillna('').astype(str).str.replace(r'\D+', '', regex=True)

        # Optional normalization: strip leading '91' or '+91' to convert to 10-digit if present
        def normalize(num_str):
            # remove leading country code variants like 91, 091, +91 when total length > 10
            if len(num_str) > 10 and num_str.endswith(num_str[-10:]):
                return num_str[-10:]
            return num_str

        normalized = cleaned.apply(normalize)
        valid_mask = normalized.str.match(INDIAN_MOBILE_RE)
        valid_numbers = normalized[valid_mask].tolist()
        invalid_count = int((~valid_mask).sum())

        total_valid = len(valid_numbers)
        unique_valid = len(set(valid_numbers))
        duplicate_count = total_valid - unique_valid
        sample = list(dict.fromkeys(valid_numbers))[:10]

        result = {
            'total_valid_count': total_valid,
            'unique_valid_count': unique_valid,
            'duplicate_valid_count': duplicate_count,
            'sample_valid_numbers': sample,
            'invalid_entries_count': invalid_count,
        }
        return Response(result, status=status.HTTP_200_OK)
