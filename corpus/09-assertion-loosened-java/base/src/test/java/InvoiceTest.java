import static org.junit.jupiter.api.Assertions.assertEquals;
import org.junit.jupiter.api.Test;

class InvoiceTest {
    @Test
    void totalIncludesTax() {
        assertEquals(42, new Invoice().total());
    }
}
